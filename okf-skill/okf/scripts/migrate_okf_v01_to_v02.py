#!/usr/bin/env python3
"""
migrate_okf_v01_to_v02.py — Rewrite an OKF v0.1 bundle into v0.2 form.

Pure standard library. Usage:

    python migrate_okf_v01_to_v02.py <bundle_root> --by <actor> [--dry-run] [--keep-timestamp]

<actor> is who is performing the migration, in the OKF actor convention
(SPEC §7): `<producer>/<version>` for an agent or tool, `human:<id>` for a
person, `process:<id>` for automation. It becomes `generated.by` on every
concept that only had a v0.1 `timestamp`.

What it changes (SPEC §13), per concept document:

  1. `timestamp: <value>`  ->  `generated: { by: <actor>, at: <value as ISO 8601 UTC> }`
     when the concept has no `generated` key. The original instant is kept
     (`+00:00` is normalized to `Z`; a date-only value becomes midnight UTC),
     so the freshness signal is not falsely reset. The `timestamp` line is
     removed unless --keep-timestamp is passed.
  2. A body `# Citations` section  ->  `sources:` frontmatter entries
     (`id`, `resource`, `title`), appended after any existing `sources`.
     Inline positional references such as `[1]` that match a numbered
     citation are rewritten to keyed footnotes `[^<id>]`, and matching
     footnote definitions are appended to the body. Citations nobody
     references in the body become uncited `sources` entries (allowed by
     §5.1), so NO footnote definition is emitted for them and NO claim is
     invented. Review the diff and attach footnotes where they belong.
  3. Root `index.md`: `okf_version: "0.1"`  ->  `"0.2"` (added if absent).
  4. Root `log.md`: a dated `**Update**` entry describing the migration is
     prepended under today's date (UTC).

Everything else in the frontmatter (order, comments, unknown keys) is preserved
verbatim: the script edits the frontmatter as text rather than re-serializing
it, so it never reorders or reformats keys it does not touch.

Exit code 0 on success, 1 if a file could not be processed. --dry-run prints
the plan and touches nothing.
"""
from __future__ import annotations

import os
import re
import sys
from datetime import datetime, timezone

RESERVED = {"index.md", "log.md"}
CITATIONS_HEADING_RE = re.compile(r"^#{1,6}\s+Citations\s*$", re.M | re.I)
HEADING_RE = re.compile(r"^#{1,6}\s+\S", re.M)
# [1] [Title](url)   |   1. [Title](url)   |   - [Title](url)   |   * [Title](url)   |   [Title](url)   |   - url
CITE_LINE_RE = re.compile(
    r"^\s*(?:\[(?P<num>\d+)\]|(?P<num2>\d+)[.)]|[-*+])?\s*"
    r"(?:\[(?P<title>[^\]]+)\]\((?P<url>[^)\s]+)\)|<?(?P<bare>[A-Za-z][A-Za-z0-9+.-]*://\S+?|/[^\s>]+)>?)"
    r"(?P<rest>.*)$")
POSITIONAL_REF_RE = re.compile(r"(?<![\[\w])\[(\d+)\](?!\()")
NON_SLUG_RE = re.compile(r"[^a-z0-9]+")


def split_frontmatter(text: str):
    bom = ""
    if text.startswith("﻿"):
        bom, text = "﻿", text[1:]
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return bom, None, text
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return bom, lines[1:i], "\n".join(lines[i + 1:])
    return bom, None, text


def normalize_ts(v: str) -> str:
    s = v.strip().strip("'\"")
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        return s + "T00:00:00Z"
    s = re.sub(r"\s+", "T", s, count=1) if " " in s and "T" not in s else s
    if s.endswith("+00:00") or s.endswith("-00:00"):
        s = s[:-6] + "Z"
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2}(\.\d+)?)?", s):
        s += "Z"  # no offset at all: treat as UTC, per this skill's date rule
    return s


def slugify(s: str, taken: set[str]) -> str:
    """Short, stable, word-boundary-safe id from a title (max ~40 chars)."""
    words = [w for w in NON_SLUG_RE.split(s.lower()) if w]
    base, out = "", []
    for w in words:
        cand = "-".join(out + [w])
        if len(cand) > 40 and out:
            break
        out.append(w)
        base = cand
    base = base[:40].rstrip("-") or "source"
    slug, n = base, 2
    while slug in taken:
        slug, n = f"{base}-{n}", n + 1
    taken.add(slug)
    return slug


def yaml_scalar(s: str) -> str:
    """Quote a scalar only when YAML would otherwise misread it.

    A URL (`https://...`) is a valid plain scalar: only `: ` (colon-space) and
    ` #` are separators, and a leading indicator character needs quoting.
    """
    if (s == "" or re.search(r": |\s#|^[\[\]{}&*!|>'\"%@`,\-?]|^\s|\s$", s)
            or s.lower() in ("true", "false", "null", "yes", "no", "~")
            or re.fullmatch(r"[-+]?\d[\d_.]*", s)):
        return "'" + s.replace("'", "''") + "'"
    return s


def extract_citations(body: str):
    """Return (body_without_section, [(num_or_None, title, url)])."""
    m = CITATIONS_HEADING_RE.search(body)
    if not m:
        return body, []
    start = m.start()
    after = body[m.end():]
    nxt = HEADING_RE.search(after)
    section = after[: nxt.start()] if nxt else after
    tail = after[nxt.start():] if nxt else ""
    cites = []
    for line in section.splitlines():
        if not line.strip():
            continue
        cm = CITE_LINE_RE.match(line)
        if not cm:
            continue
        num = cm.group("num") or cm.group("num2")
        if cm.group("url"):
            title, url = cm.group("title").strip(), cm.group("url").strip()
        else:
            url = cm.group("bare").strip()
            title = url
        cites.append((int(num) if num else None, title, url))
    new_body = (body[:start].rstrip("\n") + ("\n\n" + tail.lstrip("\n") if tail.strip() else "\n"))
    return new_body, cites


def migrate_concept(text: str, actor: str, keep_timestamp: bool):
    bom, fm_lines, body = split_frontmatter(text)
    if fm_lines is None:
        return None, ["no frontmatter (left untouched)"]
    notes = []
    top_keys = {re.match(r"([^\s:][^:]*?)\s*:", ln).group(1).strip()
                for ln in fm_lines if re.match(r"[^\s#-][^:]*?\s*:", ln)}

    # 1. timestamp -> generated
    new_fm = []
    for ln in fm_lines:
        tm = re.match(r"timestamp\s*:\s*(.+?)\s*$", ln)
        if tm and "generated" not in top_keys:
            at = normalize_ts(tm.group(1))
            new_fm.append(f"generated: {{ by: {actor}, at: {at} }}")
            notes.append(f"timestamp -> generated.at={at}")
            if keep_timestamp:
                new_fm.append(ln)
            continue
        if tm and "generated" in top_keys and not keep_timestamp:
            notes.append("dropped legacy timestamp (generated already present)")
            continue
        new_fm.append(ln)

    # 2. # Citations -> sources (+ keyed footnotes for positional refs)
    body, cites = extract_citations(body)
    if cites:
        taken = set()
        for ln in fm_lines:
            im = re.match(r"\s+-?\s*id\s*:\s*(.+?)\s*$", ln)
            if im:
                taken.add(im.group(1).strip().strip("'\""))
        entries = []
        by_num = {}
        for num, title, url in cites:
            sid = slugify(title if title != url else re.sub(r"^[a-z]+://", "", url), taken)
            entries.append((sid, title, url))
            if num is not None:
                by_num[num] = (sid, title)
        # Rewrite positional refs like [2] (not links) to [^id].
        used = set()

        def _sub(m):
            n = int(m.group(1))
            if n in by_num:
                used.add(n)
                return f"[^{by_num[n][0]}]"
            return m.group(0)

        body = POSITIONAL_REF_RE.sub(_sub, body)
        if used:
            defs = "\n".join(f"[^{by_num[n][0]}]: {by_num[n][1]}" for n in sorted(used))
            body = body.rstrip("\n") + "\n\n" + defs + "\n"
        block = ["sources:"] if "sources" not in top_keys else []
        for sid, title, url in entries:
            block.append(f"- id: {sid}")
            block.append(f"  resource: {yaml_scalar(url)}")
            if title != url:
                block.append(f"  title: {yaml_scalar(title)}")
        if "sources" in top_keys:
            # Append after the existing sources block: find its extent.
            idx = next(i for i, ln in enumerate(new_fm) if re.match(r"sources\s*:", ln))
            j = idx + 1
            while j < len(new_fm) and (new_fm[j].startswith((" ", "-")) or not new_fm[j].strip()):
                j += 1
            new_fm[j:j] = block
        else:
            new_fm.extend(block)
        notes.append(f"# Citations -> sources ({len(entries)} entries, "
                     f"{len(used)} positional refs rewritten to footnotes)")

    if not notes:
        return None, ["already v0.2 (no change)"]
    out = bom + "---\n" + "\n".join(new_fm) + "\n---" + ("\n" + body if body else "\n")
    if not out.endswith("\n"):
        out += "\n"
    return out, notes


def migrate_root_index(text: str):
    bom, fm_lines, body = split_frontmatter(text)
    if fm_lines is None:
        return bom + '---\nokf_version: "0.2"\n---\n\n' + text.lstrip("\n"), ["added okf_version 0.2"]
    new, changed = [], False
    for ln in fm_lines:
        if re.match(r"okf_version\s*:", ln):
            if '"0.2"' in ln or "'0.2'" in ln or ln.rstrip().endswith("0.2"):
                new.append(ln)
            else:
                new.append('okf_version: "0.2"')
                changed = True
        else:
            new.append(ln)
    if not any(re.match(r"okf_version\s*:", ln) for ln in new):
        new.insert(0, 'okf_version: "0.2"')
        changed = True
    if not changed:
        return None, ["okf_version already 0.2"]
    return bom + "---\n" + "\n".join(new) + "\n---\n" + body, ["okf_version -> 0.2"]


def prepend_log_entry(text: str, today: str, actor: str, n_concepts: int):
    entry = (f"## {today}\n* **Update**: Migrated the bundle from OKF v0.1 to v0.2 "
             f"({n_concepts} concept documents; `timestamp` -> `generated`, "
             f"`# Citations` -> `sources`) by `{actor}`.\n")
    m = re.search(r"^## \d{4}-\d{2}-\d{2}\s*$", text, re.M)
    if m:
        if text[m.start():].startswith(f"## {today}"):
            # Same-day heading exists: add the bullet under it.
            end = text.find("\n", m.end()) + 1
            return text[:end] + entry.split("\n", 1)[1] + text[end:]
        return text[:m.start()] + entry + "\n" + text[m.start():]
    return text.rstrip("\n") + "\n\n" + entry


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if not args or "--by" not in argv:
        print("usage: python migrate_okf_v01_to_v02.py <bundle_root> --by <actor> [--dry-run] [--keep-timestamp]")
        return 2
    root = os.path.abspath(args[0])
    try:
        actor = argv[argv.index("--by") + 1]
    except IndexError:
        print("error: --by needs an actor, e.g. --by claude-code/okf-skill or --by human:jane")
        return 2
    if not re.match(r"^(human:\S+|process:\S+|[^\s/]+/[^\s/]+)$", actor):
        print(f"error: actor {actor!r} does not follow <producer>/<version> | human:<id> | process:<id>")
        return 2
    if not os.path.isdir(root):
        print(f"error: not a directory: {root}")
        return 2
    dry = "--dry-run" in argv
    keep_ts = "--keep-timestamp" in argv
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    failures = 0
    changed_concepts = 0
    for dirpath, _d, files in os.walk(root):
        for f in sorted(files):
            if not f.lower().endswith(".md") or f.lower() in RESERVED:
                continue
            path = os.path.join(dirpath, f)
            rel = os.path.relpath(path, root).replace(os.sep, "/")
            try:
                text = open(path, encoding="utf-8").read()
                out, notes = migrate_concept(text, actor, keep_ts)
            except Exception as e:  # noqa: BLE001 - report and continue
                print(f"  FAIL    {rel}: {e}")
                failures += 1
                continue
            if out is None:
                print(f"  skip    {rel}: {'; '.join(notes)}")
                continue
            changed_concepts += 1
            print(f"  {'plan' if dry else 'update'}  {rel}: {'; '.join(notes)}")
            if not dry:
                open(path, "w", encoding="utf-8", newline="\n").write(out)

    idx = os.path.join(root, "index.md")
    if os.path.exists(idx):
        out, notes = migrate_root_index(open(idx, encoding="utf-8").read())
        print(f"  {'plan' if dry else 'update' if out else 'skip'}  index.md: {'; '.join(notes)}")
        if out and not dry:
            open(idx, "w", encoding="utf-8", newline="\n").write(out)
    else:
        print("  note    no root index.md (nothing to declare okf_version in)")

    log = os.path.join(root, "log.md")
    if changed_concepts and os.path.exists(log):
        if dry:
            print(f"  plan    log.md: prepend migration entry under {today}")
        else:
            # Read fully before opening for write: opening with "w" truncates.
            with open(log, encoding="utf-8") as fh:
                log_text = fh.read()
            new_log = prepend_log_entry(log_text, today, actor, changed_concepts)
            with open(log, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(new_log)
            print(f"  update  log.md: prepended migration entry under {today}")

    print(f"\n{'DRY RUN: ' if dry else ''}{changed_concepts} concept(s) migrated, {failures} failure(s)."
          f" Next: validate with validate_okf.py and attach footnotes where sources back specific claims.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
