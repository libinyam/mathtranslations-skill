from __future__ import annotations

import os
import stat
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / "skills" / "mathtranslation-build-verify" / "scripts" / "build_and_check.py"

CLEAN_LOG = (
    "This is XeTeX, Version 3.141592653\n"
    "Output written on main.pdf (1 page).\n"
)

MOCK_XELATEX = textwrap.dedent(
    r"""
    #!/usr/bin/env python3
    import os
    import sys
    from pathlib import Path

    root = Path.cwd()
    count_path = root / ".xelatex_count"
    n = int(count_path.read_text(encoding="utf-8")) + 1 if count_path.exists() else 1
    count_path.write_text(str(n), encoding="utf-8")

    mode = os.environ.get("MOCK_MODE", "success")
    job = os.environ.get("MT_JOB", "main")
    log_path = root / f"{job}.log"
    pdf_path = root / f"{job}.pdf"
    clean_log = (
        "This is XeTeX, Version 3.141592653\n"
        f"Output written on {job}.pdf (1 page).\n"
    )
    undef_log = (
        "This is XeTeX, Version 3.141592653\n"
        "LaTeX Warning: Reference `thm:one' on page 1 undefined on input line 4.\n"
        f"Output written on {job}.pdf (1 page).\n"
    )

    if mode == "missing-log":
        pdf_path.write_bytes(b"%PDF-fake\n")
        sys.exit(0)

    if mode == "missing-pdf":
        log_path.write_text(clean_log, encoding="utf-8")
        sys.exit(0)

    if mode == "stale-log":
        pdf_path.write_bytes(b"%PDF-fake\n")
        sys.exit(0)

    if mode == "stale-pdf":
        log_path.write_text(clean_log, encoding="utf-8")
        sys.exit(0)

    if mode == "early-undef":
        log_path.write_text(undef_log if n < 4 else clean_log, encoding="utf-8")
        pdf_path.write_bytes(b"%PDF-fake\n")
        sys.exit(0)

    if mode == "nonzero-clean-log":
        log_path.write_text(clean_log, encoding="utf-8")
        pdf_path.write_bytes(b"%PDF-fake\n")
        print("mock xelatex failed after writing a clean-looking log")
        sys.exit(1)

    if mode == "biber-needed":
        log_path.write_text(clean_log, encoding="utf-8")
        pdf_path.write_bytes(b"%PDF-fake\n")
        (root / f"{job}.bcf").write_text("bcf\n", encoding="utf-8")
        sys.exit(0)

    log_path.write_text(clean_log, encoding="utf-8")
    pdf_path.write_bytes(b"%PDF-fake\n")
    sys.exit(0)
    """
).lstrip()

MOCK_BIBER_FAIL = textwrap.dedent(
    """
    #!/usr/bin/env python3
    import sys
    print("mock biber failed")
    sys.exit(2)
    """
).lstrip()

def write_executable(path: Path, source: str) -> None:
    path.write_text(source, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IEXEC)


class BuildAndCheckTests(unittest.TestCase):
    def run_driver(
        self,
        root: Path,
        bindir: Path,
        extra_env: dict[str, str] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env["PATH"] = str(bindir) + os.pathsep + env.get("PATH", "")
        env.pop("TEXLIVE_BIN", None)
        if extra_env:
            env.update(extra_env)
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(root)],
            env=env,
            capture_output=True,
            text=True,
        )

    def make_project(self, directory: str) -> tuple[Path, Path]:
        root = Path(directory)
        bindir = root / "bin"
        bindir.mkdir()
        (root / "main.tex").write_text(
            "\\documentclass{article}\\begin{document}Hi\\end{document}\n",
            encoding="utf-8",
        )
        write_executable(bindir / "xelatex", MOCK_XELATEX)
        return root, bindir

    def test_all_success_is_clean(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root, bindir = self.make_project(directory)
            result = self.run_driver(root, bindir, {"MOCK_MODE": "success"})

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn("VERDICT", result.stdout)
            self.assertIn("CLEAN", result.stdout)
            self.assertNotIn("PROBLEMS", result.stdout)
            report = (root / "_build_report.txt").read_text(encoding="utf-8")
            self.assertIn("CLEAN", report)

    def test_nonzero_exit_with_clean_log_is_not_success(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root, bindir = self.make_project(directory)
            result = self.run_driver(
                root, bindir, {"MOCK_MODE": "nonzero-clean-log"}
            )

            self.assertNotEqual(0, result.returncode)
            self.assertNotIn("VERDICT               : CLEAN", result.stdout)
            self.assertIn("xelatex-1", result.stdout)
            self.assertIn("rc=1", result.stdout)
            self.assertIn("exited with code 1", result.stdout)
            self.assertIn("PROBLEMS", result.stdout)

    def test_missing_log_is_not_success(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root, bindir = self.make_project(directory)
            result = self.run_driver(root, bindir, {"MOCK_MODE": "missing-log"})

            self.assertNotEqual(0, result.returncode)
            self.assertNotIn("VERDICT               : CLEAN", result.stdout)
            self.assertIn("final log main.log is missing", result.stdout)
            self.assertNotIn("FileNotFoundError", result.stderr)

    def test_missing_pdf_is_not_success(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root, bindir = self.make_project(directory)
            result = self.run_driver(root, bindir, {"MOCK_MODE": "missing-pdf"})

            self.assertNotEqual(0, result.returncode)
            self.assertNotIn("VERDICT               : CLEAN", result.stdout)
            self.assertIn("final PDF main.pdf is missing", result.stdout)

    def test_stale_log_is_not_success(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root, bindir = self.make_project(directory)
            log_path = root / "main.log"
            pdf_path = root / "main.pdf"
            log_path.write_text(CLEAN_LOG, encoding="utf-8")
            pdf_path.write_bytes(b"%PDF-old\n")
            old = time.time() - 3600
            os.utime(log_path, (old, old))
            os.utime(pdf_path, (old, old))

            result = self.run_driver(root, bindir, {"MOCK_MODE": "stale-log"})

            self.assertNotEqual(0, result.returncode)
            self.assertNotIn("VERDICT               : CLEAN", result.stdout)
            self.assertIn("older than this build", result.stdout)
            self.assertIn("main.log", result.stdout)

    def test_stale_pdf_is_not_success(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root, bindir = self.make_project(directory)
            pdf_path = root / "main.pdf"
            pdf_path.write_bytes(b"%PDF-old\n")
            old = time.time() - 3600
            os.utime(pdf_path, (old, old))

            result = self.run_driver(root, bindir, {"MOCK_MODE": "stale-pdf"})

            self.assertNotEqual(0, result.returncode)
            self.assertNotIn("VERDICT               : CLEAN", result.stdout)
            self.assertIn("final PDF main.pdf is older than this build", result.stdout)

    def test_intermediate_undefined_references_are_not_failures(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root, bindir = self.make_project(directory)
            result = self.run_driver(root, bindir, {"MOCK_MODE": "early-undef"})

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn("CLEAN", result.stdout)
            self.assertIn("undefined ref         : 0", result.stdout)

    def test_biber_nonzero_exit_is_not_success(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root, bindir = self.make_project(directory)
            write_executable(bindir / "biber", MOCK_BIBER_FAIL)
            result = self.run_driver(root, bindir, {"MOCK_MODE": "biber-needed"})

            self.assertNotEqual(0, result.returncode)
            self.assertNotIn("VERDICT               : CLEAN", result.stdout)
            self.assertIn("biber exited with code 2", result.stdout)


if __name__ == "__main__":
    unittest.main()
