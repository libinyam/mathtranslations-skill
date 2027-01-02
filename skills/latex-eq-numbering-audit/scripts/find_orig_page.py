#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Locate a phrase in an original-book PDF by fuzzy search over its text layer.

Usage:
    python find_orig_page.py --pdf PATH [--offset N] PHRASE [PHRASE ...]

``--offset`` is the measured constant ``folio = index - offset`` (0-based
PyMuPDF index). Omit it to print the index only. Measure the offset on this
book; do not reuse another book's number. ``MT_ORIG_PDF`` and
``MT_FOLIO_OFFSET`` are accepted as defaults.
"""
import argparse
import os
import re
import sys

import pymupdf


def norm(s):
    return re.sub(r'[^a-z0-9]+', '', s.lower())


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--pdf', default=os.environ.get('MT_ORIG_PDF'))
    ap.add_argument('--offset', type=int, default=None)
    ap.add_argument('phrases', nargs='+')
    args = ap.parse_args()
    if not args.pdf:
        ap.error('pass --pdf PATH (or set MT_ORIG_PDF)')
    if args.offset is None and os.environ.get('MT_FOLIO_OFFSET'):
        offset = int(os.environ['MT_FOLIO_OFFSET'])
    else:
        offset = args.offset
    d = pymupdf.open(args.pdf)
    pages = [norm(d[i].get_text()) for i in range(d.page_count)]
    for phrase in args.phrases:
        n = norm(phrase)
        print('=' * 70)
        print('PHRASE: %r   (normalised len=%d)' % (phrase, len(n)))
        hits = []
        for i, t in enumerate(pages):
            k = t.find(n)
            if k >= 0:
                raw = d[i].get_text()
                # recover a readable snippet from the raw text
                pos = max(0, raw.lower().find(phrase.split()[0].lower()))
                snip = re.sub(r'\s+', ' ', raw[pos:pos + 110])
                hits.append((i, snip))
        if not hits:
            print('  no match')
        for i, snip in hits[:8]:
            if offset is None:
                print('  idx=%-4d folio=(pass --offset)  %s' % (i, snip))
            else:
                print('  idx=%-4d folio=%-4d  %s' % (i, i - offset, snip))
    return 0


if __name__ == '__main__':
    # Piped stdout on Windows uses the locale code page, which may not hold the text.
    for _stream in (sys.stdout, sys.stderr):
        if hasattr(_stream, 'reconfigure'):
            _stream.reconfigure(encoding='utf-8', errors='replace')
    sys.exit(main())
