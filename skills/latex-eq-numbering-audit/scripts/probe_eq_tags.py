#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probe equation-tag geometry AND the "gap before tag" signature.

A genuine display-equation tag is flush right while the equation itself is centred,
so there is usually a LARGE horizontal gap between the last math span and the tag.
An in-text reference such as "... by (2)." ends a justified line with only an
interword space (~3 pt) in front of the "(2)".  Measuring that gap lets us reject
the in-text false positives.
"""
import collections
import re
import sys

import pymupdf


TAG = re.compile(r'^\(\s*\d+\s*(?:[\u2032\u2019\']*)\s*\)$')


def spans_of_line(line):
    return [s for s in line['spans'] if s['text'].strip()]


def analyse(path, label, xmin, pages):
    d = pymupdf.open(path)
    print('#' * 72)
    print(label, '| page0 =', d[0].rect)
    gaps = []
    samples = []
    for i in pages:
        pg = d[i]
        for b in pg.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                ss = spans_of_line(l)
                for k, s in enumerate(ss):
                    t = s['text'].strip()
                    if s['bbox'][2] >= xmin and TAG.match(t):
                        if k > 0:
                            gap = s['bbox'][0] - ss[k - 1]['bbox'][2]
                            prev = ss[k - 1]['text'].strip()[-24:]
                        else:
                            gap = -1.0
                            prev = '(line start)'
                        gaps.append(gap)
                        samples.append((i + 1, round(gap, 1), t, prev))
    hist = collections.Counter()
    for g in gaps:
        if g < 0:
            hist['<0 (line start)'] += 1
        elif g < 4:
            hist['0-4'] += 1
        elif g < 8:
            hist['4-8'] += 1
        elif g < 15:
            hist['8-15'] += 1
        elif g < 30:
            hist['15-30'] += 1
        elif g < 60:
            hist['30-60'] += 1
        else:
            hist['>=60'] += 1
    print('candidates:', len(gaps))
    for k in ['<0 (line start)', '0-4', '4-8', '8-15', '15-30', '30-60', '>=60']:
        if hist[k]:
            print('   gap %-16s %d' % (k, hist[k]))
    print('   -- smallest-gap samples (likely in-text refs):')
    for s in sorted([x for x in samples if x[1] >= 0])[:12]:
        print('      p%-4d gap=%-6s %-6s after %r' % s)
    print()


def _pages(spec, n):
    if spec:
        a, b = spec.split(':')
        return list(range(int(a), int(b)))
    lo, hi = min(2, n), max(min(2, n), n - 2)
    step = max(1, (hi - lo) // 40)
    return list(range(lo, hi, step))[:40]


if __name__ == '__main__':
    # Piped stdout on Windows uses the locale code page, which may not hold the text.
    for _stream in (sys.stdout, sys.stderr):
        if hasattr(_stream, 'reconfigure'):
            _stream.reconfigure(encoding='utf-8', errors='replace')
    import argparse
    import os

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--pdf', action='append', required=True,
                    help='PDF to measure; repeat to compare original and translation')
    ap.add_argument('--label', action='append', default=None,
                    help='label parallel to each --pdf')
    ap.add_argument('--xmin', type=float, default=None,
                    help='right-edge threshold in pt; default 0.74 × page width')
    ap.add_argument('--pages', default=None,
                    help='0-based start:end (end exclusive). Default: a body-page sample')
    args = ap.parse_args()
    labels = args.label or []
    for i, path in enumerate(args.pdf):
        doc = pymupdf.open(path)
        width = doc[0].rect.width
        xmin = args.xmin if args.xmin is not None else 0.74 * width
        label = labels[i] if i < len(labels) else os.path.basename(path)
        print('page width %.1f pt  xmin %.1f' % (width, xmin))
        analyse(path, label, xmin, _pages(args.pages, doc.page_count))
