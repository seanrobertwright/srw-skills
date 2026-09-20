#!/usr/bin/env python3
"""
validate_okf.py — Conformance checker for Open Knowledge Format (OKF) v0.1 bundles.

Pure standard library; no dependencies. Usage:

    python validate_okf.py <bundle_root> [--strict]

ERRORS are true OKF v0.1 conformance failures and set a non-zero exit code:
  - a concept (.md that is not index.md/log.md) lacks a parseable leading YAML
    frontmatter block, or its frontmatter has no non-empty `type` field;
  - a reserved file (index.md/log.md) carries frontmatter where it is not allowed
    (only the bundle-ROOT index.md may, and only for okf_version).

WARNINGS are advisories that NEVER fail the build (the spec explicitly tolerates
them): broken intra-bundle links, missing index.md, missing recommended fields.
With --strict, warnings also produce a non-zero exit code.
"""
from __future__ import annotations

import os
import re
import sys

RESERVED = {"index.md", "log.md"}
RECOMMENDED = ("title", "description")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def split_frontmatter(text: str):
    """Return (frontmatter_str_or_None, had_opening_delim).

    Frontmatter must be the very first thing in the file: a line that is exactly
    '---', then content, then a closing '---' line.
    """
    # Tolerate a UTF-8 BOM but nothing else before the opening delimiter.
    if text.startswith("﻿"):
        text = text[1:]
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, False
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return "\n".join(lines[1:i]), True
    return None, True  # opened but never closed


def top_level_keys(fm: str) -> dict:
    """Very small YAML-ish reader: top-level `key: value` pairs only.

    Sufficient to check presence/emptiness of scalar keys like `type`. List values
    (key: followed by '- ' lines) are recorded as present with a non-empty marker.
    """
    keys: dict[str, str] = {}
    cur = None
    for raw in fm.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw[:1] in (" ", "\t"):  # indented -> child of current key
            if cur is not None and raw.strip().startswith("-"):
                keys[cur] = keys.get(cur) or "<list>"
            continue
        m = re.match(r"([A-Za-z0-9_-]+)\s*:\s*(.*)$", raw)
        if m:
            cur = m.group(1)
            keys[cur] = m.group(2).strip().strip("'\"")
    return keys


def iter_md(root: str):
    for dirpath, _dirs, files in os.walk(root):
        for f in files:
            if f.lower().endswith(".md"):
                yield os.path.join(dirpath, f)


def check_links(path: str, body: str, root: str, warnings: list):
    base = os.path.dirname(path)
    for target in LINK_RE.findall(body):
        t = target.strip()
        if not t or t.startswith(("http://", "https://", "mailto:", "#")):
            continue
        t = t.split("#", 1)[0].split("?", 1)[0]
        if not t:
            continue
        dest = os.path.join(root, t.lstrip("/")) if t.startswith("/") \
            else os.path.normpath(os.path.join(base, t))
        if t.endswith("/"):
            ok = os.path.isdir(dest)
        else:
            ok = os.path.exists(dest)
        if not ok:
            rel = os.path.relpath(path, root)
            warnings.append(f"{rel}: broken link -> {target}")


def main(argv):
    if len(argv) < 2:
        print("usage: python validate_okf.py <bundle_root> [--strict]")
        return 2
    root = os.path.abspath(argv[1])
    strict = "--strict" in argv[2:]
    if not os.path.isdir(root):
        print(f"error: not a directory: {root}")
        return 2

    errors: list[str] = []
    warnings: list[str] = []
    concept_count = 0
    dirs_with_concepts: set[str] = set()

    for path in iter_md(root):
        name = os.path.basename(path)
        rel = os.path.relpath(path, root)
        is_root_index = (os.path.dirname(path) == root and name.lower() == "index.md")
        try:
            text = open(path, "r", encoding="utf-8").read()
        except (OSError, UnicodeDecodeError) as e:
            errors.append(f"{rel}: unreadable ({e})")
            continue
        fm, had_open = split_frontmatter(text)
        body = text

        if name.lower() in RESERVED:
            if had_open:
                if is_root_index:
                    if fm is None:
                        errors.append(f"{rel}: frontmatter opened but never closed")
                    else:
                        keys = top_level_keys(fm)
                        extra = [k for k in keys if k != "okf_version"]
                        if extra:
                            warnings.append(
                                f"{rel}: root index.md frontmatter should only hold "
                                f"okf_version (found: {', '.join(extra)})")
                else:
                    errors.append(
                        f"{rel}: reserved file must NOT have frontmatter")
            continue

        # Concept document.
        concept_count += 1
        dirs_with_concepts.add(os.path.dirname(path))
        if not had_open or fm is None:
            errors.append(f"{rel}: missing/unterminated YAML frontmatter")
            continue
        keys = top_level_keys(fm)
        if not keys.get("type"):
            errors.append(f"{rel}: frontmatter missing non-empty `type`")
        for rk in RECOMMENDED:
            if rk not in keys:
                warnings.append(f"{rel}: missing recommended field `{rk}`")
        check_links(path, body, root, warnings)

    for d in sorted(dirs_with_concepts):
        if not os.path.exists(os.path.join(d, "index.md")):
            warnings.append(f"{os.path.relpath(d, root)}/: no index.md (advisory)")

    print(f"OKF v0.1 validation: {root}")
    print(f"  concepts checked: {concept_count}")
    print(f"  errors:   {len(errors)}")
    print(f"  warnings: {len(warnings)}")
    for e in errors:
        print(f"  ERROR   {e}")
    for w in warnings:
        print(f"  warning {w}")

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
