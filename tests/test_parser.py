from pathlib import Path
import pytest
from docgenerator.parser.scanner import (
    DEFAULT_IGNORE_PATTERNS,
    load_ignore_patterns,
    is_ignored,
    scan_python_files,
)

def test_load_ignore_patterns_with_docignore(tmp_path: Path):
    docignore = tmp_path / ".docignore"
    docignore.write_text("# Комментарий\nsecret_dir/\n*.tmp\n", encoding="utf-8")

    patterns = load_ignore_patterns(tmp_path)
    assert "secret_dir" in patterns
    assert "*.tmp" in patterns
    assert "# Комментарий" not in patterns
    for default_item in DEFAULT_IGNORE_PATTERNS:
        assert default_item in patterns

def test_load_ignore_patterns_cp1251_no_crash(tmp_path: Path):
    # Регрессионный тест на BUG-01 (кодировка Windows-1251)
    docignore = tmp_path / ".docignore"
    docignore.write_bytes("# Русский комментарий в CP1251\ncustom_skip/\n".encode("cp1251"))

    patterns = load_ignore_patterns(tmp_path)
    assert "custom_skip" in patterns

def test_is_ignored_leading_slash_and_default(tmp_path: Path):
    # Регрессионный тест на BUG-02 (ведущий слэш /build/)
    docignore = tmp_path / ".docignore"
    docignore.write_text("/custom_build/\n", encoding="utf-8")
    build_dir = tmp_path / "custom_build"
    build_dir.mkdir()
    (build_dir / "ignored.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "valid.py").write_text("y = 2\n", encoding="utf-8")

    found = scan_python_files(tmp_path)
    assert [p.name for p in found] == ["valid.py"]

def test_is_ignored_matches_default_and_custom():
    patterns = ["__pycache__", "build", "legacy_*"]
    assert is_ignored(Path("pkg/__pycache__/mod.cpython-311.pyc"), patterns) is True
    assert is_ignored(Path("legacy_module/old.py"), patterns) is True
    assert is_ignored(Path("src/docgenerator/main.py"), patterns) is False

def test_scan_python_files_recursive_and_sorted(tmp_path: Path):
    (tmp_path / "b_mod.py").write_text("def b(): pass\n", encoding="utf-8")
    sub = tmp_path / "subpkg"
    sub.mkdir()
    (sub / "a_mod.py").write_text("def a(): pass\n", encoding="utf-8")
    (sub / "readme.txt").write_text("text", encoding="utf-8")

    found = scan_python_files(tmp_path)
    rel_names = [p.relative_to(tmp_path).as_posix() for p in found]
    assert rel_names == ["b_mod.py", "subpkg/a_mod.py"]

def test_scan_python_files_raises_on_missing_dir(tmp_path: Path):
    missing = tmp_path / "non_existent"
    with pytest.raises(FileNotFoundError):
        scan_python_files(missing)
