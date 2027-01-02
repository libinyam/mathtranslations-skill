#!/usr/bin/env python3
"""Scan a LaTeX translation for WRONG operator-macro usage (the reader-caught class).

Usage:
    python operator_macro_scan.py <dir_or_file> [glob=*.tex]

The canonical error this catches: a translation that hand-writes
    \\operatorname{Fr}   (should be \\Frob)
    \\operatorname{N}    (should be \\Nm)
because the project defines \\Frob / \\Nm macros (in mycommand.sty; never edited)
and the translation must use them. A pattern is reported only
when the project itself defines the macro (in a .tex, .sty or .cls file);
elsewhere \\operatorname{N} is ordinary notation.

IMPORTANT: \\operatorname{Hom}, \\operatorname{Aut}, \\operatorname{Res},
\\operatorname{ord}, \\operatorname{Tr}, \\operatorname{Art} are LEGITIMATE
operator names in normal maths usage and are NOT flagged. Only extend
PROJECT_MACROS below when a specific project proves a given name should have been
a macro.

The script also prints the FULL inventory of every \\operatorname{X} token used,
so you can eyeball whether any other name should have been a project macro.

Scratch/backup dirs (_scratch, backup, *.bak) are skipped automatically.
"""
import sys, os, re, glob

# The genuinely-wrong operator names (should have been project macros). Extend
# per project ONLY with evidence; do not add Hom/Aut/Res/ord/Tr/Art here.
PROJECT_MACROS = {'Fr': 'Frob', 'N': 'Nm'}
DEFINITION = (r'\\(?:(?:re)?newcommand|providecommand|DeclareMathOperator|'
              r'(?:New|Renew)DocumentCommand|def)\*?\s*\{?\s*\\%s\b')

SKIP = ('_scratch', 'backup', '.bak')

def iter_files(target, g):
    if os.path.isdir(target):
        for f in glob.glob(os.path.join(target, "**", g), recursive=True):
            if any(s in f for s in SKIP):
                continue
            yield f
    else:
        yield target

def main():
    target = sys.argv[1]
    g = sys.argv[2] if len(sys.argv) > 2 else "*.tex"
    root = target if os.path.isdir(target) else os.path.dirname(target) or '.'
    sources = ''.join(
        open(f, encoding='utf-8', errors='replace').read()
        for ext in ('*.tex', '*.sty', '*.cls') for f in iter_files(root, ext))
    wrong = {name: macro for name, macro in PROJECT_MACROS.items()
             if re.search(DEFINITION % macro, sources)}
    inventory = {}
    errors = []
    for f in iter_files(target, g):
        txt = open(f, encoding='utf-8', errors='replace').read()
        for m in re.finditer(r'\\operatorname\{([A-Za-z]+)\}', txt):
            inventory[m.group(1)] = inventory.get(m.group(1), 0) + 1
        for name in wrong:
            for m in re.finditer(r'\\operatorname\{%s\}' % name, txt):
                ln = txt[:m.start()].count("\n") + 1
                errors.append((f, ln, m.group(0)))
    print("=== \\operatorname{X} inventory (all files) ===")
    for name, c in sorted(inventory.items(), key=lambda kv: -kv[1]):
        flag = "  <-- use the project macro \\%s" % wrong[name] if name in wrong else ""
        print("  %-6s %4d%s" % (name, c, flag))
    if not wrong:
        print("\nThis project defines neither \\Frob nor \\Nm; nothing to enforce.")
        return
    print("\n=== hand-written operators that have a project macro ===")
    if errors:
        for f, ln, s in errors:
            print("  %s:%d: %s" % (f, ln, s))
    else:
        print("  none  ->  OK")
    print("\nERROR-PATTERN operator macros found: %d" % len(errors))
    if len(errors) == 0:
        print("OK: the project macros are used everywhere.")

if __name__ == "__main__":
    # Piped stdout on Windows uses the locale code page, which may not hold the text.
    for _stream in (sys.stdout, sys.stderr):
        if hasattr(_stream, 'reconfigure'):
            _stream.reconfigure(encoding='utf-8', errors='replace')
    main()
