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

Verdict is printed and written to ``_build_report.txt``. Exit code 0 only
when every required step returns 0, the final ``<job>.log`` and ``<job>.pdf``
exist and were written during this run, and every log counter below is zero.
Judge the last xelatex log, which is what is parsed. Intermediate undefined
references are warnings: XeLaTeX still exits 0, so they are not treated as
step failures. ``-interaction=nonstopmode`` continues after errors but still
returns a non-zero status when a real error occurred.
"""
import os
import re
import shutil
import subprocess
import sys
import time

# Piped stdout on Windows uses the locale code page, which may not hold the text.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, 'reconfigure'):
        _stream.reconfigure(encoding='utf-8', errors='replace')

BASE = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.getcwd()
JOB = os.environ.get('MT_JOB', 'main')
BIN = os.environ.get('TEXLIVE_BIN')
# Filesystems may store mtimes at 1-second resolution.
MTIME_SLACK = 2.0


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


def artifact_state(path, started):
    if not os.path.isfile(path):
        return 'missing'
    if os.path.getmtime(path) < started - MTIME_SLACK:
        return 'stale'
    return 'ok'


if not os.path.isfile(os.path.join(BASE, JOB + '.tex')):
    sys.exit('no %s.tex in %s' % (JOB, BASE))

XL = tool('xelatex')
tex_args = ['-interaction=nonstopmode', '-file-line-error', JOB + '.tex']
started = time.time()
steps = []
rcs = []
rc = run('xelatex-1', [XL] + tex_args)
steps.append(('xelatex-1', rc))
rcs.append(rc)
rc = run('xelatex-2', [XL] + tex_args)
steps.append(('xelatex-2', rc))
rcs.append(rc)
if os.path.exists(os.path.join(BASE, JOB + '.bcf')):
    rc = run('biber', [tool('biber'), JOB])
    steps.append(('biber', rc))
    rcs.append(rc)
rc = run('xelatex-3', [XL] + tex_args)
steps.append(('xelatex-3', rc))
rcs.append(rc)
if os.path.exists(os.path.join(BASE, JOB + '.idx')):
    # texindy is Perl and dies on a UTF-8 locale. Force C for this step only.
    rc = run(
        'texindy',
        [tool('texindy'), '-M', 'texindy', '-I', 'xelatex', '-C', 'utf8', JOB + '.idx'],
        env={'LC_ALL': 'C', 'LANG': 'C', 'LC_CTYPE': 'C'},
    )
    steps.append(('texindy', rc))
    rcs.append(rc)
rc = run('xelatex-final', [XL] + tex_args)
steps.append(('xelatex-final', rc))
rcs.append(rc)

log_path = os.path.join(BASE, JOB + '.log')
pdf_path = os.path.join(BASE, JOB + '.pdf')
log_state = artifact_state(log_path, started)
pdf_state = artifact_state(pdf_path, started)
log = ''
if log_state != 'missing':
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
failed_steps = []
reasons = []
for name, step_rc in steps:
    lines.append('  %-22s: %d' % (name, step_rc))
    if step_rc != 0:
        failed_steps.append('%s rc=%d' % (name, step_rc))
        reasons.append('%s exited with code %d' % (name, step_rc))
if log_state == 'missing':
    reasons.append('final log %s is missing' % (JOB + '.log'))
elif log_state == 'stale':
    reasons.append(
        'final log %s is older than this build; refusing to treat it as success'
        % (JOB + '.log')
    )
if pdf_state == 'missing':
    reasons.append('final PDF %s is missing' % (JOB + '.pdf'))
elif pdf_state == 'stale':
    reasons.append(
        'final PDF %s is older than this build; refusing to treat it as success'
        % (JOB + '.pdf')
    )
# Parse counters only from a log produced by this run. A missing or stale log
# is not evidence of a clean build.
if log_state == 'ok':
    for nm, pat, fl in checks:
        n = len(re.findall(pat, log, fl))
        bad += n
        lines.append('  %-22s: %d' % (nm, n))
    pages = re.findall(r'Output written on .*?\((\d+) pages', log)
    if bad:
        reasons.append('last log has %d problem(s)' % bad)
else:
    for nm, _pat, _fl in checks:
        lines.append('  %-22s: %s' % (nm, 'n/a'))
    pages = []
lines.append('  %-22s: %s' % ('pages', pages))
lines.append('  %-22s: %s' % ('return codes', rcs))
lines.append('  %-22s: %s' % ('log', log_state))
lines.append('  %-22s: %s' % ('pdf', pdf_state))
if failed_steps:
    lines.append('  %-22s: %s' % ('failed steps', '; '.join(failed_steps)))
clean = not reasons
if clean:
    verdict = 'CLEAN'
else:
    verdict = 'PROBLEMS (%d)' % (bad if bad else len(reasons))
    for reason in reasons:
        lines.append('  %-22s: %s' % ('failure', reason))
lines.append('  %-22s: %s' % ('VERDICT', verdict))
out = '\n'.join(lines)
print('\n' + out)
report = os.path.join(BASE, '_build_report.txt')
open(report, 'w', encoding='utf-8').write(out + '\n')
sys.exit(0 if clean else 1)
