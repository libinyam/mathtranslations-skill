from __future__ import annotations

import importlib.util
import shutil
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / "scripts" / "check_repo.py"
SPEC = importlib.util.spec_from_file_location("check_repo", SCRIPT)
assert SPEC and SPEC.loader
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)


def copy_repo(destination: Path) -> None:
    for name in (
        "SKILL.md",
        "README.md",
        "README_EN.md",
        "NOTICE.md",
        "LICENSE",
        "assets",
        "references",
        "scripts",
        "skills",
        "agents",
        "tests",
        "docs",
        "examples",
        "requirements-optional.txt",
    ):
        source = ROOT / name
        target = destination / name
        if source.is_dir():
            shutil.copytree(source, target)
        elif source.is_file():
            shutil.copy2(source, target)


class RepoQualityTests(unittest.TestCase):
    def test_current_repository_passes(self) -> None:
        self.assertEqual([], CHECK.check_repo(ROOT))

    def test_logo_file_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            copy_repo(root)
            (root / "assets" / "logo.pdf").write_bytes(b"%PDF-fake")
            errors = CHECK.check_repo(root)
            self.assertTrue(any("logo.pdf" in item for item in errors))

    def test_template_logo_include_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            copy_repo(root)
            template = root / "assets" / "mathtranslations-translation-template.tex"
            template.write_text(
                template.read_text(encoding="utf-8")
                + "\n\\includegraphics{logo.pdf}\n",
                encoding="utf-8",
            )
            errors = CHECK.check_repo(root)
            self.assertTrue(any("includegraphics" in item for item in errors))

    def test_docs_requiring_logo_copy_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            copy_repo(root)
            skill = root / "SKILL.md"
            skill.write_text(
                skill.read_text(encoding="utf-8")
                + "\n把 `assets/logo.pdf` 复制进项目。\n",
                encoding="utf-8",
            )
            errors = CHECK.check_repo(root)
            self.assertTrue(any("logo.pdf" in item for item in errors))

    def test_docs_copying_official_template_logo_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            copy_repo(root)
            skill = root / "SKILL.md"
            skill.write_text(
                skill.read_text(encoding="utf-8")
                + "\n开始排版时把官方模板里的封面图标自动复制进项目。\n",
                encoding="utf-8",
            )
            errors = CHECK.check_repo(root)
            self.assertTrue(
                any("复制或检查数译 logo" in item for item in errors)
            )

    def test_docs_keeping_bundled_cover_logo_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            copy_repo(root)
            workflow = root / "references" / "workflow.md"
            workflow.write_text(
                workflow.read_text(encoding="utf-8")
                + "\n若项目已经自带封面图，保留该项目自己的文件。\n",
                encoding="utf-8",
            )
            errors = CHECK.check_repo(root)
            self.assertTrue(any("可保留的项目封面图" in item for item in errors))

    def test_missing_official_logo_policy_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            copy_repo(root)
            skill = root / "SKILL.md"
            skill.write_text(
                skill.read_text(encoding="utf-8").replace(
                    CHECK.OFFICIAL_LOGO_POLICY, "优先使用指南上的最新模板"
                ),
                encoding="utf-8",
            )
            errors = CHECK.check_repo(root)
            self.assertTrue(any("官方模板里的数译标识" in item for item in errors))

    def test_missing_reference_path_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            copy_repo(root)
            skill = root / "SKILL.md"
            skill.write_text(
                skill.read_text(encoding="utf-8")
                + "\n读 [references/missing-note.md](references/missing-note.md)。\n",
                encoding="utf-8",
            )
            errors = CHECK.check_repo(root)
            self.assertTrue(
                any("references/missing-note.md" in item for item in errors)
            )

    def test_missing_english_readme_path_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            copy_repo(root)
            readme_en = root / "README_EN.md"
            readme_en.write_text(
                readme_en.read_text(encoding="utf-8")
                + "\nSee [references/missing-en-note.md](references/missing-en-note.md).\n",
                encoding="utf-8",
            )
            errors = CHECK.check_repo(root)
            self.assertTrue(
                any(
                    "README_EN.md" in item and "references/missing-en-note.md" in item
                    for item in errors
                )
            )

    def test_skill_directory_mismatch_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            copy_repo(root)
            extra = root / "skills" / "extra-skill"
            extra.mkdir()
            (extra / "SKILL.md").write_text(
                "---\nname: extra-skill\ndescription: extra\n---\n",
                encoding="utf-8",
            )
            errors = CHECK.check_repo(root)
            self.assertTrue(any("extra-skill" in item for item in errors))


if __name__ == "__main__":
    unittest.main()
