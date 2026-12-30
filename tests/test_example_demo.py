from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]
EXAMPLE = ROOT / "examples" / "kernel-universal-property"
SOURCE_TEX = EXAMPLE / "source" / "kernel-universal-property.tex"
TRANSLATION_TEX = EXAMPLE / "translation" / "main.tex"
LABEL_RE = re.compile(r"\\label\s*\{([^{}]+)\}")
SHARED_LABELS = {
    "def:kernel",
    "thm:kernel-universal",
    "lem:kernel-subgroup",
    "eq:kernel",
    "eq:factor",
    "eq:unique",
}


def labels_in(path: Path) -> set[str]:
    return set(LABEL_RE.findall(path.read_text(encoding="utf-8")))


class ExampleDemoTests(unittest.TestCase):
    def test_example_files_exist(self) -> None:
        required = [
            EXAMPLE / "README.md",
            EXAMPLE / "LICENSE",
            EXAMPLE / "audit-report.md",
            EXAMPLE / "source-vs-translation.png",
            SOURCE_TEX,
            EXAMPLE / "source" / "kernel-universal-property.pdf",
            TRANSLATION_TEX,
            EXAMPLE / "translation" / "main.pdf",
        ]
        missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
        self.assertEqual([], missing)

    def test_example_is_original_mit_note(self) -> None:
        readme = (EXAMPLE / "README.md").read_text(encoding="utf-8")
        license_text = (EXAMPLE / "LICENSE").read_text(encoding="utf-8")
        source = SOURCE_TEX.read_text(encoding="utf-8")
        self.assertIn("MIT License", license_text)
        self.assertIn("原创", readme)
        self.assertIn("original writing", source)
        self.assertNotIn("mathtranslation.cls", source)
        self.assertNotIn("mathtranslation.cls", TRANSLATION_TEX.read_text(encoding="utf-8"))

    def test_source_and_translation_share_numbering_labels(self) -> None:
        source_labels = labels_in(SOURCE_TEX)
        translation_labels = labels_in(TRANSLATION_TEX)
        self.assertTrue(SHARED_LABELS.issubset(source_labels))
        self.assertTrue(SHARED_LABELS.issubset(translation_labels))
        self.assertEqual(SHARED_LABELS, source_labels)

    def test_required_structures_are_present(self) -> None:
        source = SOURCE_TEX.read_text(encoding="utf-8")
        translation = TRANSLATION_TEX.read_text(encoding="utf-8")
        for text in (source, translation):
            self.assertIn(r"\begin{theorem}", text)
            self.assertIn(r"\begin{proof}", text)
            self.assertIn(r"\footnote{", text)
            self.assertIn(r"\begin{tikzcd}", text)
            self.assertIn(r"\eqref{", text)
        self.assertIn(r"\documentclass[UTF8,12pt,fontset=none]{ctexart}", translation)
        self.assertIn(r"\newterm{kernel}{核}{kernel}", translation)
        self.assertIn(r"\printterminology", translation)
        self.assertNotIn(r"\includegraphics", translation)

    def test_audit_report_records_build_verdict(self) -> None:
        report = (EXAMPLE / "audit-report.md").read_text(encoding="utf-8")
        self.assertIn("VERDICT               : CLEAN", report)
        self.assertIn("TeX Live 2023/Debian", report)
        self.assertIn("退出码 0", report)
        self.assertIn("自动检查不能替代数学审校", report)

    def test_readme_links_demo_and_states_proofreading_limit(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("examples/kernel-universal-property/source-vs-translation.png", readme)
        self.assertIn("examples/kernel-universal-property/README.md", readme)
        self.assertIn("自动检查不能替代数学审校", readme)

    def test_committed_binaries_stay_small(self) -> None:
        limits = {
            EXAMPLE / "source" / "kernel-universal-property.pdf": 400_000,
            EXAMPLE / "translation" / "main.pdf": 400_000,
            EXAMPLE / "source-vs-translation.png": 500_000,
        }
        for path, limit in limits.items():
            with self.subTest(path=path.name):
                self.assertLessEqual(path.stat().st_size, limit)


if __name__ == "__main__":
    unittest.main()
