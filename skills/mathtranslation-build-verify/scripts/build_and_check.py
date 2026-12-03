# -*- coding: utf-8 -*-
"""Complete build + log verdict for a mathtranslation.cls project.

Usage:  python build_and_check.py [project_dir]
        project_dir defaults to the current working directory and must contain
        <job>.tex (job defaults to ``main``; override with MT_JOB).

Sequence (XeLaTeX, never pdfLaTeX):

    xelatex → xelatex → biber (if <job>.bcf) → xelatex
    → texindy (only if <job>.idx; C locale) → xelatex

Engines are taken from PATH. If they are not on PATH, set TEXLIVE_BIN to the
TeX Live bin directory (the script tries both ``xelatex`` and ``xelatex.exe``
there). It never passes ``-output-directory``.

This driver is the fallback when the book project has no ``tools/build.sh``.
If that script is already there and it runs the sequence above, use it
instead. This repository does not include ``tools/build.sh`` and does not
need it. Do not invent a substitute.

Verdict is printed and written to ``_build_report.txt``. Exit code 0 iff every
counter below is zero. Judge the last xelatex log, which is what is parsed.
"""
import os
import re
import shutil
import subprocess
import sys
import time

BASE = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.getcwd()
JOB = os.environ.get('MT_JOB', 'main')
BIN = os.environ.get('TEXLIVE_BIN')


def tool(name):
    if BIN:
        for cand in (os.path.join(BIN, name), os.path.join(BIN, name + '.exe')):
            if os.path.isfile(cand):
                return cand
    found = shutil.which(name)
    if not found:
        sys.exit(
            'cannot find %s on PATH. Install TeX Live or set TEXLIVE_BIN '
            'to its bin directory.' % name
        )
    return found


def run(name, args, env=None):
    e = dict(os.environ)
    if env:
        e.update(env)
    t0 = time.time()
    r = subprocess.run(args, cwd=BASE, env=e, capture_output=True)
    print('[%s] rc=%d  %.1fs' % (name, r.returncode, time.time() - t0))
    if r.returncode != 0:
        tail = (r.stdout or b'').decode('utf-8', 'replace').splitlines()[-25:]
        print('  --- tail ---')
        for line in tail:
            print('   ', line[:160])
    return r.returncode


if not os.path.isfile(os.path.join(BASE, JOB + '.tex')):
    sys.exit('no %s.tex in %s' % (JOB, BASE))

XL = tool('xelatex')
tex_args = ['-interaction=nonstopmode', '-file-line-error', JOB + '.tex']
rcs = []
rcs.append(run('xelatex-1', [XL] + tex_args))
rcs.append(run('xelatex-2', [XL] + tex_args))
if os.path.exists(os.path.join(BASE, JOB + '.bcf')):
    rcs.append(run('biber', [tool('biber'), JOB]))
rcs.append(run('xelatex-3', [XL] + tex_args))
if os.path.exists(os.path.join(BASE, JOB + '.idx')):
    # texindy is Perl and dies on a UTF-8 locale. Force C for this step only.
    rcs.append(run(
        'texindy',
        [tool('texindy'), '-M', 'texindy', '-I', 'xelatex', '-C', 'utf8', JOB + '.idx'],
        env={'LC_ALL': 'C', 'LANG': 'C', 'LC_CTYPE': 'C'},
    ))
rcs.append(run('xelatex-final', [XL] + tex_args))

log_path = os.path.join(BASE, JOB + '.log')
log = open(log_path, encoding='utf-8', errors='replace').read()
# Under -file-line-error most errors are `./file.tex:NN: msg` with NO leading `!`,
# so BOTH patterns must be counted (see SKILL.md).
checks = [
    ('! errors',           r'^! ',                                    re.M),
    ('file:line errors',   r'\.tex:[0-9]+:',                          0),
    ('Undefined control',  r'Undefined control sequence',             0),
    ('Missing character',  r'Missing character',                      0),
    ('Font shape undefined', r'Font shape .* undefined',              0),
    ('multiply-defined',   r'multiply[ -]defined',                    0),
    ('undefined ref',      r'LaTeX Warning: Reference .* undefined',  0),
    ('undefined citation', r'Citation .* undefined',                  0),
    ('Overfull \\hbox',    r'Overfull \\hbox',                        0),
    ('Overfull \\vbox',    r'Overfull \\vbox',                        0),
]
lines = ['=' * 60, 'BUILD VERDICT  %s' % BASE, '=' * 60]
bad = 0
for nm, pat, fl in checks:
    n = len(re.findall(pat, log, fl))
    bad += n
    lines.append('  %-22s: %d' % (nm, n))
pages = re.findall(r'Output written on .*?\((\d+) pages', log)
lines.append('  %-22s: %s' % ('pages', pages))
lines.append('  %-22s: %s' % ('return codes', rcs))
lines.append('  %-22s: %s' % ('VERDICT', 'CLEAN' if bad == 0 else 'PROBLEMS (%d)' % bad))
out = '\n'.join(lines)
print('\n' + out)
report = os.path.join(BASE, '_build_report.txt')
open(report, 'w', encoding='utf-8').write(out + '\n')
sys.exit(0 if bad == 0 else 1)
