#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render the right-margin equation-number band of original-book pages.

Layout:
  row  (default) -- one column per page, side by side:  compact, easy to read
  col            -- one row per page, stacked (older behaviour)

The band x in [x0,x1] contains only the flush-right "(n)" tags, so a whole section's
printed numbering can be read off with no OCR involved.

Usage: python render_orig_strip.py --pdf PATH <idx_from> <idx_to> <out.png>
              [--offset N] [--layout row|col] [--scale 3] [--band X0 X1]

``--offset`` is ``folio = index - offset``. Omit it to label strips by index.
``--band`` defaults to the right 26%% of the page (x0 = 0.74 × width), which is
the usual tag band; measure with probe_eq_tags.py before trusting it.
MT_ORIG_PDF and MT_FOLIO_OFFSET are accepted.
"""
import os
import sys

import pymupdf
from PIL import Image, ImageDraw, ImageFont


def font():
    candidates = []
    if os.environ.get('MT_FONT'):
        candidates.append(os.environ['MT_FONT'])
    candidates.extend((
        '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
        '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
        r'C:\Windows\Fonts\arialbd.ttf',
        r'C:\Windows\Fonts\arial.ttf',
    ))
    for p in candidates:
        try:
            return ImageFont.truetype(p, 22)
        except Exception:
            pass
    return ImageFont.load_default()


def _take(args, flag, n=1):
    if flag not in args:
        return None
    i = args.index(flag)
    vals = args[i + 1:i + 1 + n]
    del args[i:i + 1 + n]
    return vals[0] if n == 1 else vals


def main():
    args = sys.argv[1:]
    pdf = _take(args, '--pdf') or os.environ.get('MT_ORIG_PDF')
    offset_s = _take(args, '--offset') or os.environ.get('MT_FOLIO_OFFSET')
    offset = None if offset_s is None else int(offset_s)
    scale_s = _take(args, '--scale')
    layout = _take(args, '--layout') or 'row'
    band_vals = _take(args, '--band', 2)
    scale = 3.0 if scale_s is None else float(scale_s)
    band = None if band_vals is None else (float(band_vals[0]), float(band_vals[1]))
    if not pdf or len(args) < 3:
        print(__doc__)
        return 2
    a, b, out = int(args[0]), int(args[1]), args[2]

    d = pymupdf.open(pdf)
    tiles = []
    for i in range(a, b + 1):
        pg = d[i]
        if band is None:
            x0, x1 = 0.74 * pg.rect.width, pg.rect.width
        else:
            x0, x1 = band
        clip = pymupdf.Rect(x0, 40, x1, pg.rect.height - 40)
        pm = pg.get_pixmap(matrix=pymupdf.Matrix(scale, scale), clip=clip)
        label = i if offset is None else i - offset
        tiles.append((label, Image.frombytes('RGB', (pm.width, pm.height), pm.samples)))

    f = font()
    if layout == 'row':
        w = sum(t[1].width + 14 for t in tiles) + 20
        h = max(t[1].height for t in tiles) + 42
        cv = Image.new('RGB', (w, h), 'white')
        dr = ImageDraw.Draw(cv)
        x = 12
        for folio, img in tiles:
            dr.text((x, 8), 'p%d' % folio, fill=(180, 0, 0), font=f)
            dr.line([(x - 4, 36), (x - 4, h)], fill=(215, 215, 215), width=2)
            cv.paste(img, (x, 40))
            x += img.width + 14
    else:
        w = max(t[1].width for t in tiles) + 80
        h = sum(t[1].height + 20 for t in tiles) + 20
        cv = Image.new('RGB', (w, h), 'white')
        dr = ImageDraw.Draw(cv)
        y = 12
        for folio, img in tiles:
            dr.text((8, y + 4), 'p%d' % folio, fill=(180, 0, 0), font=f)
            cv.paste(img, (78, y))
            y += img.height + 20
    cv.save(out)
    print('saved %s  %dx%d  (%d pages, %s layout)'
          % (out, cv.width, cv.height, len(tiles), layout))
    return 0


if __name__ == '__main__':
    # Piped stdout on Windows uses the locale code page, which may not hold the text.
    for _stream in (sys.stdout, sys.stderr):
        if hasattr(_stream, 'reconfigure'):
            _stream.reconfigure(encoding='utf-8', errors='replace')
    sys.exit(main())
