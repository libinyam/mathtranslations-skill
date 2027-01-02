#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Convert hard-coded theorem/equation references to clickable commands.

This script targets the **legacy** split-file layout (``part*.tex`` by default),
not a ``mathtranslation.cls`` v3.x / ctexbook book unless that book actually
uses the same files and the ``\\thmref``-style macros this script emits.

Safe mapping rule: convert only when a UNIQUE label matches on
(1) the same file, or a counter-sharing set named in MT_GF_PARTS,
(2) the exact printed number from main.aux, (3) the matching environment type.

Configure:
    MT_ROOT       project directory (default: cwd)
    MT_PART_GLOB  glob relative to MT_ROOT (default: part*.tex)
    MT_GF_PARTS   comma-separated relative paths that share one counter scope
                  (default: empty). Example, only if the book has an appended
                  paper that continues the counters: partgf1.tex,partgf2.tex
    MT_AUX        aux path relative to MT_ROOT (default: main.aux)

Dry-run by default; ``--apply`` rewrites files in place.
"""
import glob
import re, sys, os
from collections import defaultdict

ROOT = os.environ.get("MT_ROOT", os.getcwd())
AUX = os.path.join(ROOT, os.environ.get("MT_AUX", "main.aux"))
_glob = os.environ.get("MT_PART_GLOB", "part*.tex")
PARTS = sorted(
    os.path.relpath(p, ROOT)
    for p in glob.glob(os.path.join(ROOT, _glob))
)
GF = {p.strip() for p in os.environ.get("MT_GF_PARTS", "").split(",") if p.strip()}

label_num = {}
if os.path.exists(AUX):
    txt = open(AUX, encoding="utf-8", errors="ignore").read()
    for m in re.finditer(r"\\newlabel\{([^}]*)\}\{\{([^}]*)\}\{", txt):
        label_num[m.group(1)] = m.group(2).strip()

PREFIX_ENV = {"定理": "theorem", "命题": "proposition", "引理": "lemma",
              "推论": "corollary", "定义": "definition", "注": "remark",
              "例": "example", "问题": "problem"}
PREFIX_REFC = {"定理": r"\thmref", "命题": r"\propref", "引理": r"\lemref",
               "推论": r"\corref", "定义": r"\defref", "注": r"\remref",
               "例": r"\exref", "问题": r"\probref"}

RE_THM = re.compile(r"(定理|命题|引理|推论|定义|注|例|问题)\s+(\d+\.\d+)")
RE_EQ = re.compile(r"(公式|式|方程)\s*\((\d+)\)")
RE_CHAPTER = re.compile(r"章第\s+(\d+\.\d+)")

def strip_comment(line):
    out = []; i = 0
    while i < len(line):
        c = line[i]
        if c == "\\" and i + 1 < len(line):
            out += [c, line[i+1]]; i += 2; continue
        if c == "%":
            break
        out.append(c); i += 1
    return "".join(out)

def parse_file(path):
    labels = []; stack = []
    with open(path, encoding="utf-8", errors="ignore") as fh:
        for lineno, raw in enumerate(fh, 1):
            line = strip_comment(raw)
            for bm in re.finditer(r"\\begin\{([^}]*)\}", line):
                stack.append(bm.group(1))
            for em in re.finditer(r"\\end\{([^}]*)\}", line):
                if stack and stack[-1] == em.group(1):
                    stack.pop()
            for lm in re.finditer(r"\\label\{([^}]*)\}", line):
                env = stack[-1] if stack else None
                labels.append((lm.group(1), env, label_num.get(lm.group(1), ""), lineno))
    return labels

def build_indexes():
    per_file = {}
    gf_thm = defaultdict(list); gf_eq = defaultdict(list)
    mainbook_eq = defaultdict(list)
    for part in PARTS:
        labs = parse_file(os.path.join(ROOT, part))
        per_file[part] = labs
        for (name, env, printed, ln) in labs:
            if not printed:
                continue
            if part in GF:
                (gf_eq if env == "equation" else gf_thm)[printed if env == "equation" else (env, printed)].append(name)
            else:
                if env == "equation":
                    mainbook_eq[printed].append(name)
    return per_file, gf_thm, gf_eq, mainbook_eq

def main():
    apply = "--apply" in sys.argv
    per_file, gf_thm, gf_eq, mainbook_eq = build_indexes()
    total_conv = 0; total_skip = 0
    for part in PARTS:
        in_gf = part in GF
        local_thm = defaultdict(list)
        for (name, env, printed, ln) in per_file[part]:
            if printed and env != "equation":
                local_thm[(env, printed)].append(name)
        raw_lines = open(os.path.join(ROOT, part), encoding="utf-8", errors="ignore").read().split("\n")
        conversions = []; skip = []
        for lineno, raw in enumerate(raw_lines, 1):
            clean = strip_comment(raw)
            for m in RE_THM.finditer(clean):
                prefix, num = m.group(1), m.group(2)
                env = PREFIX_ENV[prefix]
                cands = (gf_thm if in_gf else local_thm).get((env, num), [])
                cands = [c for c in cands if c]
                if len(cands) == 1:
                    s, e = m.start(), m.end()
                    if raw[s:e] == clean[s:e]:
                        conversions.append((lineno, s, e, f"{PREFIX_REFC[prefix]}{{{cands[0]}}}"))
                    else:
                        skip.append((lineno, prefix+num, "pos-mismatch"))
                else:
                    skip.append((lineno, prefix+num, f"{len(cands)} cands"))
            for m in RE_EQ.finditer(clean):
                prefix, num = m.group(1), m.group(2)
                cands = (gf_eq if in_gf else mainbook_eq).get(num, [])
                cands = [c for c in cands if c]
                if len(cands) == 1:
                    s, e = m.start(), m.end()
                    if raw[s:e] == clean[s:e]:
                        conversions.append((lineno, s, e, f"\\eqref{{{cands[0]}}}"))
                    else:
                        skip.append((lineno, prefix+"("+num+")", "pos-mismatch"))
                else:
                    skip.append((lineno, prefix+"("+num+")", f"{len(cands)} cands"))
            for m in RE_CHAPTER.finditer(clean):
                skip.append((lineno, "章第"+m.group(1), "chapter-ref(skip)"))
        if not apply:
            if conversions or skip:
                print(f"\n=== {part} ===")
                print(f"  CONVERT ({len(conversions)}):")
                for (ln, s, e, rep) in conversions:
                    print(f"    L{ln}: ...{raw_lines[ln-1][s:e]}... -> {rep}")
                print(f"  SKIP ({len(skip)}):")
                for (ln, tok, why) in skip:
                    print(f"    L{ln}: {tok}  [{why}]")
            total_conv += len(conversions); total_skip += len(skip)
        else:
            by_line = defaultdict(list)
            for (ln, s, e, rep) in conversions:
                by_line[ln].append((s, e, rep))
            new_lines = []
            for lineno, raw in enumerate(raw_lines, 1):
                if lineno in by_line:
                    r = raw
                    for (s, e, rep) in sorted(by_line[lineno], reverse=True):
                        r = r[:s] + rep + r[e:]
                    new_lines.append(r)
                else:
                    new_lines.append(raw)
            with open(os.path.join(ROOT, part), "w", encoding="utf-8") as fh:
                fh.write("\n".join(new_lines))
            total_conv += len(conversions); total_skip += len(skip)
    print(f"\n##### TOTAL convert={total_conv}  skip={total_skip}  (apply={apply})")

if __name__ == "__main__":
    # Piped stdout on Windows uses the locale code page, which may not hold the text.
    for _stream in (sys.stdout, sys.stderr):
        if hasattr(_stream, 'reconfigure'):
            _stream.reconfigure(encoding='utf-8', errors='replace')
    if not PARTS:
        sys.exit(
            "no files matched %s under %s. This converter expects the legacy "
            "part*.tex layout. Set MT_PART_GLOB only after reading the skill: "
            "mathtranslation.cls v3.x (ctexbook) does not use the \\thmref "
            "macros this script writes unless the supplied class defines them."
            % (_glob, ROOT)
        )
    main()
