from pathlib import Path
import fnmatch
from typing import List, Optional

# Стандартные служебные директории, исключаемые по умолчанию
DEFAULT_IGNORE_PATTERNS = [
    "__pycache__",
    ".git",
    ".venv",
    "venv",
    "env",
    "build",
    "dist",
    "*.egg-info",
]


def load_ignore_patterns(project_root: Path, ignore_file: Optional[Path] = None) -> List[str]:
    """
    Загружает правила исключения файлов и директорий из .docignore.
    Объединяет пользовательские шаблоны со стандартным списком исключений.
    """
    patterns = list(DEFAULT_IGNORE_PATTERNS)
    target_ignore = ignore_file or (project_root / ".docignore")

    if target_ignore.exists() and target_ignore.is_file():
        lines = target_ignore.read_text(encoding="utf-8").splitlines()
        for line in lines:
            cleaned = line.strip()
            if cleaned and not cleaned.startswith("#"):
                patterns.append(cleaned)

    return patterns


def is_ignored(relative_path: Path, patterns: List[str]) -> bool:
    """
    Проверяет, попадает ли относительный путь файла или директории
    под хотя бы одно правило исключения (fnmatch).
    """
    path_str = relative_path.as_posix()
    for part in relative_path.parts:
        for pattern in patterns:
            if fnmatch.fnmatch(part, pattern) or fnmatch.fnmatch(path_str, pattern):
                return True
    return False


def scan_python_files(
    project_root: Path,
    ignore_file: Optional[Path] = None,
    file_mask: str = "*.py",
) -> List[Path]:
    """
    Рекурсивно сканирует директорию проекта и возвращает отсортированный
    список путей ко всем найденным Python-файлам с учётом фильтрации .docignore.
    """
    root = Path(project_root).resolve()
    if not root.exists() or not root.is_dir():
        raise FileNotFoundError(f"Директория проекта не найдена: {root}")

    ignore_patterns = load_ignore_patterns(root, ignore_file)
    collected_files: List[Path] = []

    for item in root.rglob(file_mask):
        if not item.is_file():
            continue
        rel_path = item.relative_to(root)
        if not is_ignored(rel_path, ignore_patterns):
            collected_files.append(item)

    return sorted(collected_files)
