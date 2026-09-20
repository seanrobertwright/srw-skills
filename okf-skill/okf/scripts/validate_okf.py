#!/usr/bin/env python3
"""
validate_okf.py — Conformance checker for Open Knowledge Format (OKF) v0.2 bundles.

Pure standard library; no dependencies. Usage:

    python validate_okf.py <bundle_root> [--strict] [--quiet]

ERRORS are true OKF v0.2 conformance failures (SPEC §11) and set a non-zero exit code:
  - a concept (.md that is not index.md/log.md) lacks a parseable leading YAML
    frontmatter block, or its frontmatter has no non-empty `type` field;
  - an index.md carries frontmatter where it is not allowed (only the bundle-ROOT
    index.md may, and only for okf_version).

WARNINGS are advisories that NEVER fail the build (the spec explicitly tolerates
them). With --strict, warnings also produce a non-zero exit code. They cover:
  - the always-tolerated things: broken intra-bundle links, missing index.md,
    missing recommended fields (title, description);
  - v0.1 leftovers: a legacy `timestamp` key with no `generated`, a body
    `# Citations` section, `okf_version` other than "0.2";
  - malformed optional families (SPEC §5, §7, §10): `generated` without `by`,
    `verified` events without `by`/`at`, actors that do not follow the
    `<producer>/<version>` | `human:<id>` | `process:<id>` convention,
    timestamps that are not ISO 8601 with an explicit UTC offset, `status`
    outside draft|stable|deprecated, `sources` entries without `resource`,
    footnote labels that match no `sources[].id`, and Attested Computation
    concepts missing `runtime`, a computation, or executor/attester resources;
  - path-valued fields (`computation`, `executor.resource`,
    `attester.resource`, bundle-internal `sources[].resource`) that point at
    files missing from the bundle.

INFO lines are informational only (never affect the exit code): a concept whose
`stale_after` has passed, and a trust-tier summary of the bundle.

The frontmatter reader is a deliberately small YAML subset (block mappings and
lists, single-line flow mappings/lists, quoted scalars, comments). That covers
every construct the OKF spec uses. Frontmatter the subset cannot read still
counts as *present*, so it never produces a false conformance ERROR; it just
skips the family-level warnings for that file.
"""
from __future__ import annotations

import os
import re
import sys
from datetime import datetime, timezone

RESERVED = {"index.md", "log.md"}
RECOMMENDED = ("title", "description")
STATUS_VALUES = {"draft", "stable", "deprecated"}
CURRENT_VERSION = "0.2"
TIMESTAMP_FIELDS = ("generated.at", "verified[].at", "stale_after",
                    "sources[].last_modified", "usage_window.from", "usage_window.to")

LINK_RE = re.compile(r"(?<!\!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
FOOTNOTE_REF_RE = re.compile(r"\[\^([^\]\s]+)\](?!:)")
FOOTNOTE_DEF_RE = re.compile(r"^\[\^([^\]\s]+)\]:", re.M)
CITATIONS_HEADING_RE = re.compile(r"^#{1,6}\s+Citations\s*$", re.M | re.I)
COMPUTATION_HEADING_RE = re.compile(r"^#{1,6}\s+Computation\s*$", re.M | re.I)
FENCE_RE = re.compile(r"^(```|~~~)", re.M)
ISO_DT_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}[Tt ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:[Zz]|[+-]\d{2}:?\d{2})$")
ACTOR_RE = re.compile(r"^(human:\S+|process:\S+|[^\s/]+/[^\s/]+)$")
URL_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*://")


# --------------------------------------------------------------------------- #
# Frontmatter splitting
# --------------------------------------------------------------------------- #

def split_frontmatter(text: str):
    """Return (frontmatter_str_or_None, body, had_opening_delim).

    Frontmatter must be the very first thing in the file: a line that is exactly
    '---', then content, then a closing '---' line.
    """
    if text.startswith("﻿"):
        text = text[1:]
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text, False
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return "\n".join(lines[1:i]), "\n".join(lines[i + 1:]), True
    return None, text, True  # opened but never closed


# --------------------------------------------------------------------------- #
# Minimal YAML subset reader
# --------------------------------------------------------------------------- #

class YamlSubsetError(ValueError):
    pass


def _strip_comment(s: str) -> str:
    out, quote = [], None
    for i, ch in enumerate(s):
        if quote:
            out.append(ch)
            if ch == quote:
                quote = None
            continue
        if ch in ("'", '"'):
            quote = ch
            out.append(ch)
            continue
        if ch == "#" and (i == 0 or s[i - 1] in " \t"):
            break
        out.append(ch)
    return "".join(out).rstrip()


def _unquote(s: str):
    s = s.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in ("'", '"'):
        return s[1:-1]
    if s in ("", "~", "null", "Null", "NULL"):
        return None
    if s in ("true", "True", "TRUE"):
        return True
    if s in ("false", "False", "FALSE"):
        return False
    if re.fullmatch(r"-?\d+", s):
        return int(s)
    return s


def _split_flow(s: str) -> list[str]:
    """Split a flow collection body on top-level commas."""
    parts, depth, quote, cur = [], 0, None, []
    for ch in s:
        if quote:
            cur.append(ch)
            if ch == quote:
                quote = None
            continue
        if ch in ("'", '"'):
            quote = ch
            cur.append(ch)
        elif ch in "[{":
            depth += 1
            cur.append(ch)
        elif ch in "]}":
            depth -= 1
            cur.append(ch)
        elif ch == "," and depth == 0:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    if "".join(cur).strip():
        parts.append("".join(cur))
    return [p.strip() for p in parts]


def _parse_scalar_or_flow(s: str):
    s = s.strip()
    if s.startswith("{") and s.endswith("}"):
        out = {}
        for item in _split_flow(s[1:-1]):
            if not item:
                continue
            if ":" not in item:
                raise YamlSubsetError(f"bad flow mapping item: {item!r}")
            k, v = item.split(":", 1)
            out[k.strip().strip("'\"")] = _parse_scalar_or_flow(v)
        return out
    if s.startswith("[") and s.endswith("]"):
        return [_parse_scalar_or_flow(x) for x in _split_flow(s[1:-1]) if x != ""]
    return _unquote(s)


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _parse_block(lines: list[str], i: int, indent: int):
    """Parse a block node (mapping or list) whose items sit at `indent`."""
    if i >= len(lines):
        return None, i
    if lines[i].lstrip().startswith("- "):
        return _parse_list(lines, i, indent)
    return _parse_map(lines, i, indent)


def _continuation(lines, i, indent, first: str):
    """Join a scalar/flow value with any deeper-indented continuation lines.

    A scalar can have no children in YAML, so every following line indented
    past the key is part of the same value (a wrapped plain scalar, as PyYAML
    emits, or a flow collection split across lines).
    """
    parts = [first]
    while i < len(lines) and _indent(lines[i]) > indent:
        parts.append(lines[i].strip())
        i += 1
    return " ".join(parts), i


def _parse_map(lines, i, indent):
    out = {}
    while i < len(lines):
        line = lines[i]
        ind = _indent(line)
        if ind < indent:
            break
        if ind > indent:
            raise YamlSubsetError(f"unexpected indent at line {i + 1}")
        stripped = line.strip()
        if stripped.startswith("- "):
            break
        m = re.match(r"([^:\s][^:]*?)\s*:(?:\s+(.*))?$", stripped)
        if not m:
            raise YamlSubsetError(f"expected `key: value` at line {i + 1}: {stripped!r}")
        key = m.group(1).strip().strip("'\"")
        rest = (m.group(2) or "").strip()
        i += 1
        if rest in ("|", ">", "|-", ">-", "|+", ">+"):
            buf = []
            while i < len(lines) and (not lines[i].strip() or _indent(lines[i]) > indent):
                buf.append(lines[i].strip())
                i += 1
            out[key] = " ".join(b for b in buf if b)
        elif rest == "":
            # Child block, list at same indent, or null.
            if i < len(lines) and _indent(lines[i]) > indent:
                out[key], i = _parse_block(lines, i, _indent(lines[i]))
            elif i < len(lines) and _indent(lines[i]) == indent and lines[i].strip().startswith("- "):
                out[key], i = _parse_list(lines, i, indent)
            else:
                out[key] = None
        else:
            rest, i = _continuation(lines, i, indent, rest)
            out[key] = _parse_scalar_or_flow(rest)
    return out, i


def _parse_list(lines, i, indent):
    out = []
    while i < len(lines):
        line = lines[i]
        ind = _indent(line)
        if ind < indent:
            break
        if ind > indent:
            raise YamlSubsetError(f"unexpected indent at line {i + 1}")
        stripped = line.strip()
        if not stripped.startswith("- ") and stripped != "-":
            break
        item = stripped[1:].strip()
        i += 1
        if item == "":
            if i < len(lines) and _indent(lines[i]) > indent:
                val, i = _parse_block(lines, i, _indent(lines[i]))
            else:
                val = None
            out.append(val)
        elif re.match(r"[^:\s][^:]*?\s*:(\s|$)", item) and not item.startswith(("{", "[", "'", '"')):
            # `- key: value` starts an inline block mapping; continuation lines
            # are indented past the dash.
            child_indent = ind + 2
            rest = [" " * child_indent + item]
            while i < len(lines) and (_indent(lines[i]) >= child_indent):
                rest.append(lines[i])
                i += 1
            val, _ = _parse_map(rest, 0, child_indent)
            out.append(val)
        else:
            item, i = _continuation(lines, i, ind, item)
            out.append(_parse_scalar_or_flow(item))
    return out, i


def parse_yaml_subset(fm: str) -> dict:
    lines = [_strip_comment(ln) for ln in fm.splitlines()]
    lines = [ln for ln in lines if ln.strip()]
    if not lines:
        return {}
    data, i = _parse_map(lines, 0, _indent(lines[0]))
    if i != len(lines):
        raise YamlSubsetError(f"trailing content at line {i + 1}")
    return data


def top_level_keys(fm: str) -> dict:
    """Fallback reader: top-level `key: value` pairs only (for conformance)."""
    keys: dict[str, str] = {}
    cur = None
    for raw in fm.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw[:1] in (" ", "\t"):
            if cur is not None and raw.strip().startswith("-"):
                keys[cur] = keys.get(cur) or "<list>"
            continue
        m = re.match(r"([A-Za-z0-9_-]+)\s*:\s*(.*)$", raw)
        if m:
            cur = m.group(1)
            keys[cur] = m.group(2).strip().strip("'\"")
    return keys


# --------------------------------------------------------------------------- #
# Checks
# --------------------------------------------------------------------------- #

def iter_md(root: str):
    for dirpath, _dirs, files in os.walk(root):
        for f in files:
            if f.lower().endswith(".md"):
                yield os.path.join(dirpath, f)


FENCED_BLOCK_RE = re.compile(r"^(```|~~~)[^\n]*\n.*?^\1[ \t]*$", re.M | re.S)
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")


def strip_code(body: str) -> str:
    """Blank out fenced blocks and inline code spans.

    Links, footnote labels, and headings that appear *inside* code are examples
    or quoted text, not claims about this bundle, so body scans ignore them.
    Line structure is preserved so headings elsewhere still match.
    """
    body = FENCED_BLOCK_RE.sub(lambda m: "\n" * m.group(0).count("\n"), body)
    return INLINE_CODE_RE.sub("", body)


def resolve_path(root: str, base: str, target: str) -> str:
    return (os.path.join(root, target.lstrip("/")) if target.startswith("/")
            else os.path.normpath(os.path.join(base, target)))


def check_links(rel: str, path: str, body: str, root: str, warnings: list):
    base = os.path.dirname(path)
    for target in LINK_RE.findall(body):
        t = target.strip()
        if not t or t.startswith(("http://", "https://", "mailto:", "#")) or URL_RE.match(t):
            continue
        t = t.split("#", 1)[0].split("?", 1)[0]
        if not t:
            continue
        dest = resolve_path(root, base, t)
        ok = os.path.isdir(dest) if t.endswith("/") else os.path.exists(dest)
        if not ok:
            warnings.append(f"{rel}: broken link -> {target}")


def is_iso_datetime(v) -> bool:
    return isinstance(v, str) and bool(ISO_DT_RE.match(v.strip()))


def parse_iso(v: str):
    s = v.strip()
    if s.endswith(("Z", "z")):
        s = s[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        return None
    return dt if dt.tzinfo else None


def check_actor(rel: str, field: str, v, warnings: list):
    if not isinstance(v, str) or not ACTOR_RE.match(v.strip()):
        warnings.append(
            f"{rel}: `{field}` should follow the actor convention "
            f"(<producer>/<version> | human:<id> | process:<id>), got {v!r}")


def check_timestamp(rel: str, field: str, v, warnings: list):
    if v is None:
        return
    if not is_iso_datetime(v):
        warnings.append(
            f"{rel}: `{field}` should be an ISO 8601 datetime with an explicit "
            f"UTC offset (e.g. 2026-06-30T14:00:00Z), got {v!r}")


def check_path_field(rel: str, path: str, field: str, v, root: str, warnings: list):
    """Warn when a path-valued field names a bundle file that does not exist.

    SPEC §6.2 allows an absolute URL, a `/`-prefixed bundle-relative path, or a
    relative path. In practice (the upstream reference bundle, SPEC §10.2's own
    example) an unprefixed relative path is written from the bundle root, so a
    relative value is accepted if it resolves from EITHER the file's directory
    or the bundle root.
    """
    if not isinstance(v, str) or not v.strip():
        return
    t = v.strip()
    if URL_RE.match(t) or " " in t:  # URL, or a scope descriptor (§5.1)
        return
    if not (t.startswith("/") or t.startswith(".") or "/" in t or t.endswith((".md", ".py", ".sql"))):
        return
    candidates = [resolve_path(root, os.path.dirname(path), t)]
    if not t.startswith("/"):
        candidates.append(os.path.normpath(os.path.join(root, t)))
    if not any(os.path.exists(c) for c in candidates):
        warnings.append(f"{rel}: `{field}` points at a missing bundle file -> {t}")


def normalize_verified(v):
    if v is None:
        return []
    if isinstance(v, dict):
        return [v]
    if isinstance(v, list):
        return v
    return [v]


def trust_tier(fm: dict) -> str:
    events = [e for e in normalize_verified(fm.get("verified")) if isinstance(e, dict)]
    if not events:
        return "unverified"
    for e in events:
        if str(e.get("by") or "").startswith("human:"):
            return "human-reviewed"
    return "machine-confirmed"


def check_families(rel: str, path: str, fm: dict, body: str, root: str,
                   warnings: list, info: list, now: datetime):
    raw_body = body          # fences are needed to find a `# Computation` block
    body = strip_code(body)  # everything else ignores code

    # --- v0.1 leftovers ---------------------------------------------------- #
    if "timestamp" in fm and "generated" not in fm:
        warnings.append(
            f"{rel}: legacy v0.1 `timestamp` (superseded by `generated: {{ by, at }}` in v0.2)")
    if CITATIONS_HEADING_RE.search(body):
        warnings.append(
            f"{rel}: legacy v0.1 `# Citations` section (superseded by `sources` "
            f"frontmatter + footnotes in v0.2)")

    # --- trust: generated / verified -------------------------------------- #
    gen = fm.get("generated")
    if gen is not None:
        if not isinstance(gen, dict):
            warnings.append(f"{rel}: `generated` should be a mapping {{ by, at }}")
        else:
            if not gen.get("by"):
                warnings.append(f"{rel}: `generated` is missing required `by`")
            else:
                check_actor(rel, "generated.by", gen["by"], warnings)
            check_timestamp(rel, "generated.at", gen.get("at"), warnings)
    ver = fm.get("verified")
    if ver is not None:
        for n, ev in enumerate(normalize_verified(ver)):
            if not isinstance(ev, dict):
                warnings.append(f"{rel}: `verified[{n}]` should be a mapping {{ by, at }}")
                continue
            if not ev.get("by"):
                warnings.append(f"{rel}: `verified[{n}]` is missing `by`")
            else:
                check_actor(rel, f"verified[{n}].by", ev["by"], warnings)
            if not ev.get("at"):
                warnings.append(f"{rel}: `verified[{n}]` is missing `at`")
            else:
                check_timestamp(rel, f"verified[{n}].at", ev["at"], warnings)

    # --- lifecycle: status / stale_after ---------------------------------- #
    status = fm.get("status")
    if status is not None and status not in STATUS_VALUES:
        warnings.append(
            f"{rel}: `status` should be one of draft|stable|deprecated, got {status!r}")
    stale = fm.get("stale_after")
    if stale is not None:
        check_timestamp(rel, "stale_after", stale, warnings)
        if is_iso_datetime(stale):
            dt = parse_iso(stale)
            if dt and now >= dt:
                info.append(f"{rel}: stale since {stale} (status={status or 'stable'})")

    # --- provenance: sources / usage_window / footnotes ------------------- #
    ids: set[str] = set()
    sources = fm.get("sources")
    if sources is not None:
        if not isinstance(sources, list):
            warnings.append(f"{rel}: `sources` should be a list of entries")
            sources = []
        for n, src in enumerate(sources):
            if not isinstance(src, dict):
                warnings.append(f"{rel}: `sources[{n}]` should be a mapping with `resource`")
                continue
            if not src.get("resource"):
                warnings.append(f"{rel}: `sources[{n}]` is missing required `resource`")
            else:
                check_path_field(rel, path, f"sources[{n}].resource", src["resource"], root, warnings)
            if src.get("id"):
                ids.add(str(src["id"]))
            check_timestamp(rel, f"sources[{n}].last_modified", src.get("last_modified"), warnings)
            if "usage_count" in src and not isinstance(src["usage_count"], int):
                warnings.append(f"{rel}: `sources[{n}].usage_count` should be an integer")
            uw = src.get("usage_window")
            if isinstance(uw, dict):
                check_timestamp(rel, f"sources[{n}].usage_window.from", uw.get("from"), warnings)
                check_timestamp(rel, f"sources[{n}].usage_window.to", uw.get("to"), warnings)
    uw = fm.get("usage_window")
    if uw is not None:
        if not isinstance(uw, dict):
            warnings.append(f"{rel}: `usage_window` should be a mapping {{ from, to }}")
        else:
            check_timestamp(rel, "usage_window.from", uw.get("from"), warnings)
            check_timestamp(rel, "usage_window.to", uw.get("to"), warnings)

    refs = set(FOOTNOTE_REF_RE.findall(body))
    defs = set(FOOTNOTE_DEF_RE.findall(body))
    for label in sorted(refs | defs):
        if label not in ids:
            warnings.append(
                f"{rel}: footnote [^{label}] matches no `sources[].id` "
                f"(v0.2 attribution keys footnotes to source ids)")
    for label in sorted(refs - defs):
        warnings.append(f"{rel}: footnote [^{label}] is referenced but never defined")

    # --- attested computation --------------------------------------------- #
    if str(fm.get("type") or "").strip().lower() == "attested computation":
        if not fm.get("runtime"):
            warnings.append(f"{rel}: Attested Computation is missing required `runtime`")
        comp = fm.get("computation")
        has_fence_section = bool(COMPUTATION_HEADING_RE.search(body)) and bool(FENCE_RE.search(raw_body))
        if comp:
            check_path_field(rel, path, "computation", comp, root, warnings)
        elif not has_fence_section:
            warnings.append(
                f"{rel}: Attested Computation has neither `computation:` nor a fenced "
                f"block under `# Computation`")
        params = fm.get("parameters")
        if params is not None:
            if not isinstance(params, list):
                warnings.append(f"{rel}: `parameters` should be a list of {{ name, type, required }}")
            else:
                for n, p in enumerate(params):
                    if not isinstance(p, dict) or not p.get("name"):
                        warnings.append(f"{rel}: `parameters[{n}]` is missing `name`")
        for fld in ("executor", "attester"):
            block = fm.get(fld)
            if block is None:
                warnings.append(f"{rel}: Attested Computation has no `{fld}`")
            elif not isinstance(block, dict) or not block.get("resource"):
                warnings.append(f"{rel}: `{fld}` should be a mapping with `resource`")
            else:
                check_path_field(rel, path, f"{fld}.resource", block["resource"], root, warnings)
        ex = fm.get("executor")
        if isinstance(ex, dict) and ex.get("receipt") is not None and not isinstance(ex["receipt"], list):
            warnings.append(f"{rel}: `executor.receipt` should be a list of field names")


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #

def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if not args:
        print("usage: python validate_okf.py <bundle_root> [--strict] [--quiet]")
        return 2
    root = os.path.abspath(args[0])
    strict = "--strict" in argv
    quiet = "--quiet" in argv
    if not os.path.isdir(root):
        print(f"error: not a directory: {root}")
        return 2

    now = datetime.now(timezone.utc)
    errors: list[str] = []
    warnings: list[str] = []
    info: list[str] = []
    concept_count = 0
    dirs_with_concepts: set[str] = set()
    tiers = {"unverified": 0, "machine-confirmed": 0, "human-reviewed": 0}
    statuses = {"draft": 0, "stable": 0, "deprecated": 0}
    declared_version = None

    for path in sorted(iter_md(root)):
        name = os.path.basename(path)
        rel = os.path.relpath(path, root).replace(os.sep, "/")
        is_root_index = (os.path.dirname(path) == root and name.lower() == "index.md")
        try:
            text = open(path, "r", encoding="utf-8").read()
        except (OSError, UnicodeDecodeError) as e:
            errors.append(f"{rel}: unreadable ({e})")
            continue
        fm_text, body, had_open = split_frontmatter(text)

        if name.lower() in RESERVED:
            if had_open:
                if is_root_index:
                    if fm_text is None:
                        errors.append(f"{rel}: frontmatter opened but never closed")
                    else:
                        keys = top_level_keys(fm_text)
                        extra = [k for k in keys if k != "okf_version"]
                        if extra:
                            warnings.append(
                                f"{rel}: root index.md frontmatter should only hold "
                                f"okf_version (found: {', '.join(extra)})")
                        declared_version = keys.get("okf_version")
                        if declared_version and declared_version != CURRENT_VERSION:
                            warnings.append(
                                f"{rel}: okf_version is \"{declared_version}\"; this checker "
                                f"targets v{CURRENT_VERSION} (migrate, then declare \"{CURRENT_VERSION}\")")
                elif name.lower() == "index.md":
                    errors.append(f"{rel}: index.md must NOT have frontmatter (only the bundle root may)")
                else:
                    warnings.append(
                        f"{rel}: log.md carries frontmatter; SPEC §9 defines log.md as a "
                        f"plain dated list (consumers will ignore it)")
            continue

        # Concept document.
        concept_count += 1
        dirs_with_concepts.add(os.path.dirname(path))
        if not had_open or fm_text is None:
            errors.append(f"{rel}: missing/unterminated YAML frontmatter")
            continue
        keys = top_level_keys(fm_text)
        if not keys.get("type"):
            errors.append(f"{rel}: frontmatter missing non-empty `type`")
        for rk in RECOMMENDED:
            if rk not in keys:
                warnings.append(f"{rel}: missing recommended field `{rk}`")
        check_links(rel, path, strip_code(body), root, warnings)

        try:
            fm = parse_yaml_subset(fm_text)
        except YamlSubsetError as e:
            warnings.append(f"{rel}: frontmatter uses YAML beyond this checker's subset "
                            f"({e}); family checks skipped")
            continue
        check_families(rel, path, fm, body, root, warnings, info, now)
        tiers[trust_tier(fm)] += 1
        st = fm.get("status") if fm.get("status") in STATUS_VALUES else "stable"
        statuses[st] += 1

    for d in sorted(dirs_with_concepts):
        if not os.path.exists(os.path.join(d, "index.md")):
            warnings.append(f"{os.path.relpath(d, root).replace(os.sep, '/')}/: no index.md (advisory)")

    print(f"OKF v{CURRENT_VERSION} validation: {root}")
    print(f"  declared okf_version: {declared_version or '(none)'}")
    print(f"  concepts checked: {concept_count}")
    print(f"  trust tiers: {tiers['human-reviewed']} human-reviewed, "
          f"{tiers['machine-confirmed']} machine-confirmed, {tiers['unverified']} unverified")
    print(f"  status: {statuses['stable']} stable, {statuses['draft']} draft, "
          f"{statuses['deprecated']} deprecated; {len(info)} stale")
    print(f"  errors:   {len(errors)}")
    print(f"  warnings: {len(warnings)}")
    for e in errors:
        print(f"  ERROR   {e}")
    if not quiet:
        for w in warnings:
            print(f"  warning {w}")
        for i in info:
            print(f"  info    {i}")

    if errors:
        print("\nRESULT: NON-CONFORMANT")
        return 1
    if warnings and strict:
        print("\nRESULT: conformant (warnings present, --strict)")
        return 1
    print("\nRESULT: conformant")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
