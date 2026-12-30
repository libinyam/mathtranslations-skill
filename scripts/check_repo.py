#!/usr/bin/env python3
"""Check repository conventions for the MathTranslations skill."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


SKIP_DIR_NAMES = {".git", "__pycache__", ".venv", "venv"}
BOOK_PROJECT_FILES = (
    "mathtranslation.cls",
    "mathtranslations-translation-template.cls",
    "tools/build.sh",
    "tools/figcrop.py",
    "tools/rewire_figures.py",
)
OPTIONAL_DOC_NAMES = {
    "mathtranslation.cls",
    "tools/build.sh",
    "tools/figcrop.py",
    "tools/rewire_figures.py",
    "tools/_figoverride.json",
    "ocr_batch.py",
    "winocr.ps1",
    "tlbmk.py",
    "build_t1.py",
    "scan_ocr4.py",
    "rebase_index.py",
    "compare_eq_numbers",
    "compare_eq_numbers.py",
    "mathtranslations-translation-template.zip",
    "MathTranslations-Template.zip",
    "MathTranslations-Template.tex",
    "MathTranslations-Template.pdf",
}
OPTIONAL_HINT_RE = re.compile(
    r"本仓库不包含|不在本仓库|书籍项目|只有该项目|只有项目|只有该项目已经|"
    r"项目里已经有|项目里本来就有|项目已经有|项目已经提供|不要另写|不要另造|"
    r"不需要它|可选"
)
MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
BACKTICK_RE = re.compile(r"`([^`]+)`")
THIS_SKILL_SCRIPT_RE = re.compile(r"<this-skill>/(scripts/[A-Za-z0-9_./-]+)")
SKILL_PATH_RE = re.compile(r"(?<![A-Za-z0-9._/-])skills/([A-Za-z0-9._-]+)(?:/SKILL\.md)?")
FRONTMATTER_NAME_RE = re.compile(r"(?m)^name:\s*(\S+)\s*$")
LOGO_INCLUDE_RE = re.compile(
    r"\\includegraphics(?:\[[^\]]*\])?\s*\{[^}]*logo\.pdf[^}]*\}",
    re.IGNORECASE,
)
LOGO_COPY_RE = re.compile(
    r"(复制|拷贝|copy).{0,24}logo|logo.{0,24}(复制|拷贝|copy)|"
    r"配合\s*`?logo\.pdf`?|检查\s*logo|LogoFile|"
    r"封面图标|graphics/logo",
    re.IGNORECASE,
)
KEEP_PROJECT_COVER_RE = re.compile(
    r"自带封面图|保留该项目自己的文件|保留项目自己的封面|已经自带封面"
)
OFFICIAL_LOGO_POLICY = "不要把官方模板里的数译标识复制进项目"
OFFICIAL_LOGO_POLICY_FILES = (
    "SKILL.md",
    "references/workflow.md",
    "references/mathtranslations-template.md",
)
PATH_TOKEN_RE = re.compile(
    r"^(?:<this-skill>/)?"
    r"(?:skills|references|assets|agents|tests|scripts)/"
    r"[A-Za-z0-9_./-]+$"
)
BARE_SCRIPT_RE = re.compile(r"^[A-Za-z0-9_.-]+\.py$")
REPO_PREFIXES = ("skills/", "references/", "assets/", "agents/", "tests/", "scripts/")


def repo_root_from(start: Path | None = None) -> Path:
    if start is not None:
        return start.resolve()
    return Path(__file__).resolve().parents[1]


def iter_files(root: Path, suffixes: tuple[str, ...]) -> list[Path]:
    files: list[Path] = []
    for path in root.rglob("*"):
        if any(part in SKIP_DIR_NAMES for part in path.parts):
            continue
        if path.is_file() and path.suffix.lower() in suffixes:
            files.append(path)
    return sorted(files)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def skill_dirs(root: Path) -> list[Path]:
    skills = root / "skills"
    if not skills.is_dir():
        return []
    return sorted(path for path in skills.iterdir() if path.is_dir())


def skill_name_from_doc(path: Path, root: Path) -> str | None:
    try:
        relative = path.resolve().relative_to(root.resolve())
    except ValueError:
        return None
    parts = relative.parts
    if len(parts) >= 2 and parts[0] == "skills":
        return parts[1]
    return None


def first_path_token(raw: str) -> str:
    token = raw.strip().strip("<>")
    token = token.split()[0] if token else token
    token = token.split("#", 1)[0]
    return token.rstrip(".,;:)")


def looks_like_repo_path(token: str) -> bool:
    if not token or token.startswith(("http://", "https://", "mailto:")):
        return False
    if any(marker in token for marker in ("*", "{", "}", "\\")):
        return False
    if token.startswith("<") and not token.startswith("<this-skill>/"):
        return False
    if token in OPTIONAL_DOC_NAMES or token.startswith("tools/"):
        return False
    if token.startswith(REPO_PREFIXES) or token.startswith("<this-skill>/"):
        return True
    return bool(BARE_SCRIPT_RE.match(token))


def resolve_candidate(root: Path, doc: Path, token: str) -> Path | None:
    if token.startswith("<this-skill>/"):
        skill = skill_name_from_doc(doc, root)
        if not skill:
            return None
        return root / "skills" / skill / token[len("<this-skill>/") :]

    if token.startswith("scripts/"):
        skill = skill_name_from_doc(doc, root)
        if skill:
            local = root / "skills" / skill / token
            if local.exists():
                return local
        return root / token

    if token.startswith(REPO_PREFIXES):
        return root / token

    if BARE_SCRIPT_RE.match(token):
        skill = skill_name_from_doc(doc, root)
        if skill:
            local = root / "skills" / skill / "scripts" / token
            if local.exists():
                return local
            sibling = doc.parent / token
            if sibling.exists():
                return sibling
        relative = doc.parent / token
        if relative.exists():
            return relative
        root_script = root / "scripts" / token
        if root_script.exists():
            return root_script
        return local if skill else relative

    relative = (doc.parent / token).resolve()
    try:
        relative.relative_to(root.resolve())
    except ValueError:
        return None
    return relative


def line_allows_missing(line: str, token: str) -> bool:
    if token in OPTIONAL_DOC_NAMES or token.startswith("tools/"):
        return True
    return bool(OPTIONAL_HINT_RE.search(line))


def check_logo_absent(root: Path) -> list[str]:
    errors: list[str] = []
    for path in root.rglob("*"):
        if any(part in SKIP_DIR_NAMES for part in path.parts):
            continue
        if path.is_file() and path.name.lower() == "logo.pdf":
            errors.append(f"{path.relative_to(root)}: 仓库不得再分发 logo.pdf")

    template = root / "assets" / "mathtranslations-translation-template.tex"
    if not template.is_file():
        errors.append("缺少 assets/mathtranslations-translation-template.tex")
        return errors

    template_text = read_text(template)
    if LOGO_INCLUDE_RE.search(template_text):
        errors.append(
            "assets/mathtranslations-translation-template.tex: "
            "封面不得再 \\includegraphics logo.pdf"
        )
    if re.search(r"logo\.pdf", template_text, re.IGNORECASE):
        errors.append(
            "assets/mathtranslations-translation-template.tex: 不得再依赖 logo.pdf"
        )

    for path in iter_files(root, (".md", ".tex", ".yml", ".yaml")):
        relative = path.relative_to(root)
        if relative.as_posix() == "NOTICE.md":
            continue
        text = read_text(path)
        if re.search(r"logo\.pdf", text, re.IGNORECASE):
            errors.append(f"{relative}: 文档不得再要求使用 logo.pdf")
        if path.suffix.lower() == ".md" and LOGO_COPY_RE.search(text):
            errors.append(f"{relative}: 文档不得再要求复制或检查数译 logo")
        if path.suffix.lower() == ".md" and KEEP_PROJECT_COVER_RE.search(text):
            errors.append(
                f"{relative}: 不得把官方模板自带的数译标识当成可保留的项目封面图"
            )

    for relative in OFFICIAL_LOGO_POLICY_FILES:
        path = root / relative
        if not path.is_file():
            errors.append(f"缺少 {relative}")
            continue
        if OFFICIAL_LOGO_POLICY not in read_text(path):
            errors.append(
                f"{relative}: 必须写明默认新建译本时不要把官方模板里的数译标识复制进项目"
            )
    return errors


def check_book_project_files_absent(root: Path) -> list[str]:
    errors: list[str] = []
    for relative in BOOK_PROJECT_FILES:
        if (root / relative).exists():
            errors.append(f"{relative}: 书籍项目专用文件不应放进本仓库")
    return errors


def check_skill_catalog(root: Path) -> list[str]:
    errors: list[str] = []
    directories = skill_dirs(root)
    names = [path.name for path in directories]
    if not names:
        return ["skills/ 下没有专项技能目录"]

    root_skill = root / "SKILL.md"
    readme = root / "README.md"
    if not root_skill.is_file():
        errors.append("缺少根目录 SKILL.md")
        return errors
    root_text = read_text(root_skill)
    readme_text = read_text(readme) if readme.is_file() else ""

    listed_in_root = set(SKILL_PATH_RE.findall(root_text))
    listed_in_readme = {
        name
        for name in names
        if re.search(rf"`{re.escape(name)}`", readme_text)
    }

    for directory in directories:
        skill_md = directory / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"skills/{directory.name}/: 缺少 SKILL.md")
            continue
        match = FRONTMATTER_NAME_RE.search(read_text(skill_md))
        if not match:
            errors.append(f"skills/{directory.name}/SKILL.md: 缺少 frontmatter name")
        elif match.group(1) != directory.name:
            errors.append(
                f"skills/{directory.name}/SKILL.md: name {match.group(1)!r} "
                f"与目录名不一致"
            )
        expected = f"skills/{directory.name}/SKILL.md"
        if expected not in root_text:
            errors.append(f"根 SKILL.md 未列出 {expected}")
        if directory.name not in listed_in_readme:
            errors.append(f"README.md 未列出专项技能 {directory.name}")

    for name in sorted(listed_in_root):
        if name not in names:
            errors.append(f"根 SKILL.md 引用了不存在的专项技能 skills/{name}")

    count_match = re.search(r"`skills/` 下有(.+?)个技能", root_text)
    if count_match:
        raw = count_match.group(1)
        numerals = {
            "十二": 12,
            "十三": 13,
            "十一": 11,
            "十": 10,
        }
        expected_count = numerals.get(raw)
        if expected_count is None and raw.isdigit():
            expected_count = int(raw)
        if expected_count is not None and expected_count != len(names):
            errors.append(
                f"根 SKILL.md 写有 {raw} 个技能，但 skills/ 下实际有 {len(names)} 个"
            )
    return errors


def extract_doc_tokens(text: str) -> list[tuple[int, str, str]]:
    found: list[tuple[int, str, str]] = []
    for number, line in enumerate(text.splitlines(), start=1):
        for match in MD_LINK_RE.finditer(line):
            token = first_path_token(match.group(1))
            if token and not token.startswith("#") and not token.startswith(
                ("http://", "https://", "mailto:")
            ):
                found.append((number, token, line))
        for match in THIS_SKILL_SCRIPT_RE.finditer(line):
            found.append((number, f"<this-skill>/{match.group(1)}", line))
        for match in BACKTICK_RE.finditer(line):
            token = first_path_token(match.group(1))
            if looks_like_repo_path(token):
                found.append((number, token, line))
        for match in SKILL_PATH_RE.finditer(line):
            found.append((number, f"skills/{match.group(1)}", line))
    return found


def check_referenced_paths(root: Path) -> list[str]:
    errors: list[str] = []
    docs = [root / "SKILL.md", root / "README.md", root / "README_EN.md"]
    docs.extend(iter_files(root / "references", (".md",)))
    docs.extend(iter_files(root / "docs", (".md",)))
    docs.extend(path / "SKILL.md" for path in skill_dirs(root))

    seen: set[tuple[str, str]] = set()
    for doc in docs:
        if not doc.is_file():
            errors.append(f"缺少 {doc.relative_to(root)}")
            continue
        relative_doc = doc.relative_to(root).as_posix()
        for number, token, line in extract_doc_tokens(read_text(doc)):
            key = (relative_doc, token)
            if key in seen:
                continue
            seen.add(key)
            if token.startswith(("http://", "https://", "mailto:")):
                continue
            if token in OPTIONAL_DOC_NAMES or token.startswith("tools/"):
                continue
            resolved = resolve_candidate(root, doc, token)
            if resolved is None:
                continue
            if resolved.exists():
                continue
            if line_allows_missing(line, token):
                continue
            errors.append(f"{relative_doc}:{number}: 引用路径不存在: {token}")
    return errors


def check_repo(root: Path | None = None) -> list[str]:
    root = repo_root_from(root)
    errors: list[str] = []
    errors.extend(check_logo_absent(root))
    errors.extend(check_book_project_files_absent(root))
    errors.extend(check_skill_catalog(root))
    errors.extend(check_referenced_paths(root))
    return errors


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Check MathTranslations skill repository conventions."
    )
    parser.add_argument(
        "root",
        nargs="?",
        type=Path,
        default=None,
        help="Repository root (defaults to the parent of scripts/)",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    errors = check_repo(args.root)
    for message in errors:
        print(f"ERROR: {message}")
    if errors:
        print(f"Repository check failed: {len(errors)} error(s).")
        return 1
    print("Repository check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
