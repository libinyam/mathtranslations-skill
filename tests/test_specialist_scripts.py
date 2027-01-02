from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]
FIDELITY = ROOT / "skills" / "latex-translation-fidelity-audit" / "scripts"


def run(script: Path, *args: str, **env: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True,
        encoding="utf-8",
        env={**os.environ, **env},
    )


class SectionParityTests(unittest.TestCase):
    def project(self, directory: str) -> str:
        chapters = Path(directory) / "chapters"
        chapters.mkdir()
        (chapters / "ch01.tex").write_text(
            "\\section{群}\n\\subsection*{习题}\n\\phantomsection\n"
            "\\begin{exercise}证明.\\end{exercise}\n\\section{环}\n",
            encoding="utf-8",
        )
        (chapters / "ch06.tex").write_text("\\section{复形}\n", encoding="utf-8")
        return directory

    def test_roman_arabic_and_padded_keys_find_a_missing_section(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = self.project(directory)
            for expect in ("I=2,VI=3", "1=2,6=3", "01=2,06=3"):
                with self.subTest(expect=expect):
                    result = run(
                        FIDELITY / "section_parity.py", project, "--expect", expect
                    )
                    self.assertEqual(1, result.returncode)
                    self.assertIn("ch06.tex  has 1 section(s)", result.stdout)

    def test_matching_project_is_clean(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            result = run(
                FIDELITY / "section_parity.py",
                self.project(directory),
                "--expect",
                "I=2,VI=1",
            )
            self.assertEqual(0, result.returncode, result.stdout)
            self.assertIn("no structural problem found", result.stdout)

    def test_missing_chapter_file_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            result = run(
                FIDELITY / "section_parity.py",
                self.project(directory),
                "--expect",
                "I=2,VI=1,VII=4",
            )
            self.assertEqual(1, result.returncode)
            self.assertIn("chapter 7 is in --expect", result.stdout)


class OperatorMacroTests(unittest.TestCase):
    def test_reports_only_when_the_project_defines_the_macro(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            tex = Path(directory) / "main.tex"
            tex.write_text("$\\operatorname{N}(x)$\n", encoding="utf-8")
            script = FIDELITY / "operator_macro_scan.py"
            self.assertNotIn("main.tex:1", run(script, directory).stdout)
            (Path(directory) / "my.sty").write_text(
                "\\DeclareMathOperator{\\Nm}{N}\n", encoding="utf-8"
            )
            self.assertIn("main.tex:1", run(script, directory).stdout)


class ConsoleEncodingTests(unittest.TestCase):
    def test_chinese_output_survives_a_western_code_page(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "main.tex").write_text(
                "由定理 2.3 可知.\n", encoding="utf-8"
            )
            result = run(
                ROOT / "scripts" / "audit_latex.py",
                directory,
                PYTHONIOENCODING="cp1252",
            )
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertIn("定理 2.3", result.stdout)


if __name__ == "__main__":
    unittest.main()
