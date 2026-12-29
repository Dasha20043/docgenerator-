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
    assert "secret_dir/" in patterns
    assert "*.tmp" in patterns
    assert "# Комментарий" not in patterns
    for default_item in DEFAULT_IGNORE_PATTERNS:
        assert default_item in patterns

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

    # Папка __pycache__ должна быть проигнорирована
    cache = tmp_path / "__pycache__"
    cache.mkdir()
    (cache / "cached.py").write_text("x = 1\n", encoding="utf-8")

    found = scan_python_files(tmp_path)
    rel_names = [p.relative_to(tmp_path).as_posix() for p in found]
    assert rel_names == ["b_mod.py", "subpkg/a_mod.py"]

def test_scan_python_files_raises_on_missing_dir(tmp_path: Path):
    missing = tmp_path / "non_existent"
    with pytest.raises(FileNotFoundError):
        scan_python_files(missing)
