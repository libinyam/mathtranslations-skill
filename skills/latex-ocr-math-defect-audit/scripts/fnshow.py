"""Print the full text of selected footnotes (by file and source line).

Usage:
    python fnshow.py FILE:LINE [FILE:LINE ...]

Example:
    python fnshow.py chapters/ch01.tex:38

There is no built-in list of lines. Pass the locations the audit just reported.
"""
import io
import sys

BS = chr(92)


def find_footnotes(text):
    needle = BS + 'footnote{'
    out = []
    k = 0
    while True:
        p = text.find(needle, k)
        if p < 0:
            break
        i = p + len(needle)
        depth = 1
        j = i
        while j < len(text) and depth:
            c = text[j]
            if c == BS:
                j += 2
                continue
            if c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
            j += 1
        out.append((text[:p].count(chr(10)) + 1, text[i:j - 1]))
        k = j
    return out


def parse_target(spec):
    path, sep, line = spec.rpartition(':')
    if not sep or not line.isdigit():
        sys.exit('expected FILE:LINE, got %r' % spec)
    return path, int(line)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    for spec in sys.argv[1:]:
        path, ln = parse_target(spec)
        found = False
        for line_no, body in find_footnotes(io.open(path, encoding='utf-8').read()):
            if line_no == ln:
                print('=' * 78)
                print('%s:%d' % (path, ln))
                print(body)
                found = True
                break
        if not found:
            print('=' * 78)
            print('%s:%d  NOT FOUND' % (path, ln))
    return 0


if __name__ == '__main__':
    # Piped stdout on Windows uses the locale code page, which may not hold the text.
    for _stream in (sys.stdout, sys.stderr):
        if hasattr(_stream, 'reconfigure'):
            _stream.reconfigure(encoding='utf-8', errors='replace')
    sys.exit(main())
