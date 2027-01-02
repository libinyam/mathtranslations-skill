#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify flagged (chapter.section) numbering against the original book.

Prints the rendered sequence from the aux next to the original's tag sequence
for that section, bounded by the next section heading.

The heading parser expects macros shaped like ``\\ChapterMacro{ROMAN}{title}``
and ``\\SectionMacro{N}{title}``. One re-typeset book used ``yoschapter`` /
``yossection``; pass those names if that is the markup you have. This is not a
parser for ordinary ``\\section{title}``.

Tag extraction is optional. It uses a book-project module
``compare_eq_numbers`` only when that project already provides::

    extract(pdf_path, xmin, page_indices) -> iterable of {'page', 'num'}

``page`` is the 1-based PDF page. This repository does not include that
module and does not need it. Do not invent a substitute. Without the module
this script exits and says so.

Usage:
    python verify_sections.py --pdf ORIG.pdf --chapter-cmd CMD --section-cmd CMD \\
        [--offset N] [--xmin X] [--aux main.aux] [--chapters 'chapters/chap*.tex'] \\
        CH.SEC [CH.SEC ...]
"""
import glob
import os
import re
import sys

FO = chr(92)


def latex_cmd(name):
    return re.escape(FO + name)


def norm(s):
    return re.sub(r'[^a-z0-9]+', '', s.lower())


def plain(s):
    s = re.sub(FO + FO + r'[a-zA-Z]+\s*', ' ', s)
    s = re.sub(r'[{}$^_\\]', ' ', s)
    s = s.replace('*', '')
    return re.sub(r'\s+', ' ', s).strip()


AUX_PATH = 'main.aux'


def aux_map():
    out = {}
    for line in open(AUX_PATH, encoding='utf-8'):
        m = re.match(r'\\newlabel\{(eq:[^}]*)\}\{\{([^}]*)\}\{(\d+)\}', line.strip())
        if m:
            out[m.group(1)] = (m.group(2), int(m.group(3)))
    return out


CHAPTER_GLOB = 'chapters/chap*.tex'


def find_file(ch):
    for p in sorted(glob.glob(CHAPTER_GLOB)):
        if 'eq:' + ch + '.' in open(p, encoding='utf-8').read():
            return p
    return None


def headings(path, section_cmd):
    """{section_int_or_0: title}, in source order."""
    txt = open(path, encoding='utf-8').read()
    out = {}
    pat = latex_cmd(section_cmd) + r'(?:\[[^\]]*\])?\s*\{(\d+)\}\{(.*?)\}'
    for m in re.finditer(pat, txt, re.S):
        out[int(m.group(1))] = m.group(2)
    return out


def main():
    args = sys.argv[1:]

    def take(flag, n=1):
        if flag not in args:
            return None
        i = args.index(flag)
        vals = args[i + 1:i + 1 + n]
        del args[i:i + 1 + n]
        return vals[0] if n == 1 else vals

    pdf = take('--pdf') or os.environ.get('MT_ORIG_PDF')
    chapter_cmd = take('--chapter-cmd')
    section_cmd = take('--section-cmd')
    offset_s = take('--offset') or os.environ.get('MT_FOLIO_OFFSET')
    xmin_s = take('--xmin') or os.environ.get('MT_TAG_XMIN')
    aux = take('--aux') or 'main.aux'
    chapters = take('--chapters') or 'chapters/chap*.tex'
    keys = [a for a in args if not a.startswith('-')]
    if not pdf or not chapter_cmd or not section_cmd or not keys:
        print(__doc__)
        return 2
    try:
        import pymupdf
    except ImportError:
        print('pymupdf is required (import pymupdf). It is not bundled.')
        return 2
    try:
        import compare_eq_numbers as C
    except ImportError:
        print(
            'compare_eq_numbers is an optional module from the book project, '
            'not part of this repository. Use it only when the project already '
            'provides extract(pdf_path, xmin, page_indices). This repository '
            'does not need that module. Do not invent a substitute.'
        )
        return 2
    offset = None if offset_s is None else int(offset_s)
    global AUX_PATH, CHAPTER_GLOB
    AUX_PATH = aux
    CHAPTER_GLOB = chapters
    A = aux_map()
    od = pymupdf.open(pdf)
    width = od[0].rect.width
    xmin = float(xmin_s) if xmin_s is not None else 0.74 * width
    pages_txt = [norm(od[i].get_text()) for i in range(od.page_count)]

    def first_hit(title, frm=0):
        t = norm(plain(title))
        if not t:
            return None
        for i in range(frm, od.page_count):
            if t in pages_txt[i]:
                return i
        return None

    for key in keys:
        ch, sec = key.split('.')
        path = find_file(ch)
        print('=' * 74)
        if not path:
            print('%s   (no source file)' % key)
            continue
        HS = headings(path, section_cmd)
        chap = re.search(latex_cmd(chapter_cmd) + r'\s*\{' + ch + r'\}\{(.*?)\}',
                         open(path, encoding='utf-8').read())
        cur_title = HS.get(int(sec)) if sec.isdigit() and int(sec) > 0 else (
            chap.group(1) if chap else None)
        nxt = None
        if sec.isdigit():
            cands = sorted(k for k in HS if k > int(sec))
            if cands:
                nxt = HS[cands[0]]
        print('%s   file=%s   "%s"' % (key, path, plain(cur_title or '?')[:58]))
        if nxt:
            print('   next section: "%s"' % plain(nxt)[:58])

        start = first_hit(cur_title)
        end = first_hit(nxt) if nxt else None
        if end is None:
            end = (start + 5) if start is not None else None
        if start is None:
            print('   !! section start not found in original')
            continue
        if offset is None:
            print('   orig pages: idx %d..%d   (pass --offset to print folios)'
                  % (start, end - 1))
        else:
            print('   orig pages: idx %d..%d   (folio %d..%d)'
                  % (start, end - 1, start - offset, end - 1 - offset))

        src = open(path, encoding='utf-8').read()
        names = ['eq:' + key + '.' + n for n in
                 re.findall(re.escape('label{eq:' + key + '.') + r'([^}]*)\}', src)]
        ours = [(n.split('.')[-1], A.get(n, ('?', -1))[0]) for n in names]

        rows = list(C.extract(pdf, xmin, list(range(start, end))))
        bypage = {}
        for r in rows:
            bypage.setdefault(r['page'], []).append(r['num'])

        def folio_label(p):
            # extract() reports 1-based PDF pages; index = p - 1
            if offset is None:
                return 'p%d' % p
            return 'f%d' % (p - 1 - offset)

        ostr = ' | '.join('%s:%s' % (folio_label(p), ','.join(bypage[p]))
                          for p in sorted(bypage))
        print('   OURS n=%-3d %s' % (len(ours), ' '.join('%s=%s' % o for o in ours)))
        print('   ORIG n=%-3d %s' % (len(rows), ostr))
        print('   -> OURS %d vs ORIG %d   delta %+d'
              % (len(ours), len(rows), len(ours) - len(rows)))
    return 0


if __name__ == '__main__':
    # Piped stdout on Windows uses the locale code page, which may not hold the text.
    for _stream in (sys.stdout, sys.stderr):
        if hasattr(_stream, 'reconfigure'):
            _stream.reconfigure(encoding='utf-8', errors='replace')
    sys.exit(main())
