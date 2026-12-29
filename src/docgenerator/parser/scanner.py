import fnmatch
import logging
from pathlib import Path
from typing import List, Optional

logger = logging.getLogger(__name__)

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
    Загружает правила исключения из .docignore с безопасной обработкой кодировок
    и нормализацией ведущих/завершающих слэшей.
    """
    patterns = list(DEFAULT_IGNORE_PATTERNS)
    target_ignore = ignore_file or (project_root / ".docignore")

    if target_ignore.exists() and target_ignore.is_file():
        # Исправление BUG-01: безопасное чтение файла с заменой некорректных символов
        raw_text = target_ignore.read_text(encoding="utf-8", errors="replace")
        for line in raw_text.splitlines():
            cleaned = line.strip()
            if not cleaned or cleaned.startswith("#"):
                continue
            # Исправление BUG-02: нормализация слэшей (например, '/build/' -> 'build')
            normalized = cleaned.strip("/")
            if normalized:
                patterns.append(normalized)
        logger.info("Загружено %d правил исключения из %s", len(patterns), target_ignore)

    return patterns

def is_ignored(relative_path: Path, patterns: List[str]) -> bool:
    """
    Проверяет, попадает ли относительный путь файла или любая его родительская
    директория под правила исключения.
    """
    path_str = relative_path.as_posix().strip("/")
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
    Рекурсивно сканирует проект и возвращает отсортированный список Python-файлов.
    """
    root = Path(project_root).resolve()
    if not root.exists() or not root.is_dir():
        logger.error("Директория проекта не найдена: %s", root)
        raise FileNotFoundError(f"Директория проекта не найдена: {root}")

    ignore_patterns = load_ignore_patterns(root, ignore_file)
    collected_files: List[Path] = []

    for item in root.rglob(file_mask):
        if not item.is_file():
            continue
        rel_path = item.relative_to(root)
        if not is_ignored(rel_path, ignore_patterns):
            collected_files.append(item)

    logger.info("Сканирование завершено: найдено %d файлов в %s", len(collected_files), root)
    return sorted(collected_files)
