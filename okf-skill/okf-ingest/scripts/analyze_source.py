#!/usr/bin/env python3
"""
analyze_source.py — Inventory a source tree to inform an OKF ingest decision.

Pure standard library. Usage:

    python analyze_source.py <path> [--json] [--top N]

Produces a deterministic scan: file/extension counts and sizes, markdown stats
(frontmatter, wikilinks), detected source-type signals, OKF signals (a declared
okf_version; counts of v0.1 leftovers such as `timestamp` keys and `# Citations`
sections that the okf skill's migrator rewrites), top-level structure, and
segments that should likely be excluded (build output, vendored deps, VCS, large
binaries). It does NOT decide the verdict — it gives the agent signals; the
fully/partially/none call is made with reference/decision-framework.md.
"""
from __future__ import annotations

import json
import os
import re
import sys

# Directories not worth descending into; presence is itself a signal.
PRUNE_DIRS = {
    ".git", "node_modules", ".venv", "venv", "env", "__pycache__", "dist",
    "build", ".next", ".nuxt", "target", "out", ".idea", ".vscode", ".cache",
    "vendor", ".terraform", ".gradle", "bin", "obj",
}
# Files/dirs that signal a source type. {signal: (kind, evidence)}
SIGNAL_FILES = {
    "mkdocs.yml": "docs-site:MkDocs", "mkdocs.yaml": "docs-site:MkDocs",
    "docusaurus.config.js": "docs-site:Docusaurus",
    "docusaurus.config.ts": "docs-site:Docusaurus",
    "conf.py": "docs-site:Sphinx?", "book.toml": "docs-site:mdBook",
    "package.json": "code:Node", "pyproject.toml": "code:Python",
    "setup.py": "code:Python", "go.mod": "code:Go", "cargo.toml": "code:Rust",
    "pom.xml": "code:Java/Maven", "build.gradle": "code:Java/Gradle",
    "gemfile": "code:Ruby", "composer.json": "code:PHP",
}
SIGNAL_DIRS = {
    ".obsidian": "second-brain:Obsidian", "logseq": "second-brain:Logseq",
    "journals": "second-brain:Logseq?", "pages": "second-brain:Logseq?",
    ".git": "vcs:git",
}
CODE_EXT = {
    ".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".rs", ".java", ".rb", ".php",
    ".c", ".cpp", ".h", ".hpp", ".cs", ".kt", ".swift", ".scala", ".sh", ".ps1",
}
DOC_EXT = {".md", ".markdown", ".mdx", ".rst", ".txt", ".org", ".adoc"}
DATA_EXT = {".json", ".csv", ".yaml", ".yml", ".toml", ".xml", ".sql"}
BINARY_EXT = {
    ".png", ".jpg", ".jpeg", ".gif", ".pdf", ".zip", ".tar", ".gz", ".mp4",
    ".mov", ".mp3", ".woff", ".woff2", ".ttf", ".ico", ".exe", ".dll", ".bin",
}
SECRET_HINTS = re.compile(r"(^\.env|\.pem$|\.key$|id_rsa|secrets?\b|credential)", re.I)
WIKILINK = re.compile(r"\[\[[^\]]+\]\]")
OKF_VERSION_RE = re.compile(r"^okf_version\s*:\s*['\"]?([0-9.]+)['\"]?\s*$", re.M)
LEGACY_TIMESTAMP_RE = re.compile(r"^timestamp\s*:", re.M)
LEGACY_CITATIONS_RE = re.compile(r"^#{1,6}\s+Citations\s*$", re.M | re.I)
LARGE_FILE = 5 * 1024 * 1024  # 5 MB


def has_frontmatter(path: str) -> bool:
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            first = fh.readline()
            if first.lstrip("﻿").strip() != "---":
                return False
            for _ in range(200):
                line = fh.readline()
                if not line:
                    return False
                if line.strip() == "---":
                    return True
    except OSError:
        return False
    return False


def has_wikilinks(path: str) -> bool:
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            return bool(WIKILINK.search(fh.read(200_000)))
    except OSError:
        return False


def scan(root: str, top_n: int):
    ext_count, ext_bytes = {}, {}
    total_files = total_bytes = 0
    md_total = md_frontmatter = md_wikilinks = 0
    okf_version_seen = False
    okf_version = None
    legacy_timestamp = legacy_citations = 0
    signals, pruned, excludes, large = set(), set(), [], []
    code_files = doc_files = data_files = 0

    for dirpath, dirnames, filenames in os.walk(root):
        # Record + prune noisy dirs (but note them as signals/excludes).
        for d in list(dirnames):
            low = d.lower()
            if low in SIGNAL_DIRS:
                signals.add(SIGNAL_DIRS[low])
            if low in PRUNE_DIRS:
                pruned.add(d)
                excludes.append(os.path.relpath(os.path.join(dirpath, d), root))
                dirnames.remove(d)

        for f in filenames:
            fp = os.path.join(dirpath, f)
            low = f.lower()
            ext = os.path.splitext(f)[1].lower()
            try:
                size = os.path.getsize(fp)
            except OSError:
                size = 0
            total_files += 1
            total_bytes += size
            ext_count[ext] = ext_count.get(ext, 0) + 1
            ext_bytes[ext] = ext_bytes.get(ext, 0) + size

            if low in SIGNAL_FILES:
                signals.add(SIGNAL_FILES[low])
            if SECRET_HINTS.search(low):
                excludes.append(os.path.relpath(fp, root) + "  (possible secret)")
            if size >= LARGE_FILE or ext in BINARY_EXT:
                if size >= LARGE_FILE:
                    large.append((os.path.relpath(fp, root), size))
            if ext in CODE_EXT:
                code_files += 1
            elif ext in DOC_EXT:
                doc_files += 1
            elif ext in DATA_EXT:
                data_files += 1

            if ext in (".md", ".markdown", ".mdx"):
                md_total += 1
                if has_frontmatter(fp):
                    md_frontmatter += 1
                    try:
                        head = open(fp, encoding="utf-8", errors="ignore").read(200_000)
                    except OSError:
                        head = ""
                    if low == "index.md" and dirpath == root:
                        vm = OKF_VERSION_RE.search(head)
                        if vm:
                            okf_version_seen = True
                            okf_version = vm.group(1)
                    elif low not in ("index.md", "log.md"):
                        # OKF v0.1 leftovers (superseded in v0.2 by `generated` / `sources`).
                        if LEGACY_TIMESTAMP_RE.search(head):
                            legacy_timestamp += 1
                        if LEGACY_CITATIONS_RE.search(head):
                            legacy_citations += 1
                if has_wikilinks(fp):
                    md_wikilinks += 1

    # Heuristic source-type guess.
    guess = []
    if okf_version_seen or (md_total and md_frontmatter / max(md_total, 1) > 0.6 and md_total > 2):
        if okf_version_seen:
            label = f"existing/partial OKF bundle (okf_version {okf_version})"
        elif legacy_timestamp or legacy_citations:
            label = "existing/partial OKF bundle (v0.1-style, undeclared)"
        else:
            label = "markdown-with-frontmatter (bundle-like)"
        guess.append(label)
    if legacy_timestamp or legacy_citations:
        guess.append("needs v0.1 -> v0.2 migration (okf skill: migrate_okf_v01_to_v02.py)")
    if any(s.startswith("second-brain") for s in signals) or (md_wikilinks and md_total and md_wikilinks / md_total > 0.3):
        guess.append("second brain (Obsidian/Logseq-style)")
    if any(s.startswith("docs-site") for s in signals):
        guess.append("documentation site")
    if any(s.startswith("code") for s in signals) or code_files > doc_files:
        guess.append("code repository")
    if not guess:
        guess.append("generic docs/notes" if doc_files else "unclassified")

    top = lambda d: sorted(d.items(), key=lambda kv: kv[1], reverse=True)[:top_n]
    return {
        "root": root,
        "total_files": total_files,
        "total_bytes": total_bytes,
        "top_extensions": [
            {"ext": e or "(none)", "count": c, "bytes": ext_bytes.get(e, 0)}
            for e, c in top(ext_count)
        ],
        "markdown": {
            "total": md_total, "with_frontmatter": md_frontmatter,
            "with_wikilinks": md_wikilinks,
        },
        "okf": {
            "okf_version": okf_version,
            "legacy_v01_timestamp": legacy_timestamp,
            "legacy_v01_citations": legacy_citations,
        },
        "content_mix": {"code_files": code_files, "doc_files": doc_files,
                        "data_files": data_files},
        "signals": sorted(signals),
        "pruned_dirs": sorted(pruned),
        "likely_excludes": sorted(set(excludes)),
        "large_files": [{"path": p, "bytes": b} for p, b in sorted(large, key=lambda x: -x[1])[:top_n]],
        "source_type_guess": guess,
        "top_level": sorted(os.listdir(root)) if os.path.isdir(root) else [os.path.basename(root)],
    }


def report(r: dict) -> str:
    L = []
    L.append(f"Source scan: {r['root']}")
    L.append(f"  type guess:  {', '.join(r['source_type_guess'])}")
    L.append(f"  total:       {r['total_files']} files, {r['total_bytes']/1024/1024:.1f} MB")
    m = r["markdown"]
    L.append(f"  markdown:    {m['total']} (.md), {m['with_frontmatter']} w/ frontmatter, {m['with_wikilinks']} w/ wikilinks")
    o = r.get("okf") or {}
    if o.get("okf_version") or o.get("legacy_v01_timestamp") or o.get("legacy_v01_citations"):
        L.append(f"  okf:         okf_version={o.get('okf_version') or '(undeclared)'}, "
                 f"v0.1 leftovers: {o.get('legacy_v01_timestamp', 0)} `timestamp`, "
                 f"{o.get('legacy_v01_citations', 0)} `# Citations`")
    c = r["content_mix"]
    L.append(f"  mix:         {c['code_files']} code, {c['doc_files']} doc, {c['data_files']} data files")
    if r["signals"]:
        L.append(f"  signals:     {', '.join(r['signals'])}")
    L.append("  top extensions: " + ", ".join(f"{e['ext']}={e['count']}" for e in r["top_extensions"]))
    L.append("  top level:   " + ", ".join(r["top_level"][:25]))
    if r["pruned_dirs"]:
        L.append("  pruned dirs: " + ", ".join(r["pruned_dirs"]))
    if r["likely_excludes"]:
        L.append("  likely excludes:")
        for e in r["likely_excludes"][:20]:
            L.append(f"    - {e}")
    if r["large_files"]:
        L.append("  large files:")
        for lf in r["large_files"]:
            L.append(f"    - {lf['path']} ({lf['bytes']/1024/1024:.1f} MB)")
    return "\n".join(L)


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if not args:
        print("usage: python analyze_source.py <path> [--json] [--top N]")
        return 2
    root = os.path.abspath(args[0])
    if not os.path.exists(root):
        print(f"error: path not found: {root}")
        return 2
    top_n = 15
    if "--top" in argv:
        try:
            top_n = int(argv[argv.index("--top") + 1])
        except (ValueError, IndexError):
            pass
    if os.path.isfile(root):
        # Single-file source: report minimally.
        size = os.path.getsize(root)
        r = {"root": root, "total_files": 1, "total_bytes": size,
             "top_extensions": [{"ext": os.path.splitext(root)[1] or "(none)", "count": 1, "bytes": size}],
             "markdown": {"total": 1 if root.lower().endswith((".md", ".markdown", ".mdx")) else 0,
                          "with_frontmatter": int(has_frontmatter(root)),
                          "with_wikilinks": int(has_wikilinks(root))},
             "okf": {"okf_version": None, "legacy_v01_timestamp": 0, "legacy_v01_citations": 0},
             "content_mix": {"code_files": 0, "doc_files": 1, "data_files": 0},
             "signals": [], "pruned_dirs": [], "likely_excludes": [],
             "large_files": [], "source_type_guess": ["single large document"],
             "top_level": [os.path.basename(root)]}
    else:
        r = scan(root, top_n)

    if "--json" in argv:
        print(json.dumps(r, indent=2))
    else:
        print(report(r))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
