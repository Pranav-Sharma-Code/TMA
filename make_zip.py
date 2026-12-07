"""Build the submission ZIP.

WHAT: packs this project into <PROJECT_NAME>.zip with exactly ONE folder at the ZIP root.
WHY : the brief's validator needs a single project folder at the root, at least one .py
      file, and no secrets / local DB / generated files.
HOW : walk the project, skip excluded names (and this script + the ZIP itself),
      and store every file under "<PROJECT_NAME>/..." inside the ZIP.
Run  : python make_zip.py
"""
import zipfile
from pathlib import Path

# Change this to the name the course asks for, e.g. "tma_21f1234567".
PROJECT_NAME = "tma_project"

ROOT = Path(__file__).resolve().parent
ZIP_PATH = ROOT / f"{PROJECT_NAME}.zip"

# Folders never packed: dependencies, build output, caches, git history, study copy.
EXCLUDE_DIRS = {".venv", "node_modules", "dist", "__pycache__", ".pytest_cache",
                ".git", ".idea", ".vscode", "learning_reference", "exports"}
# Files never packed: secrets, local DB, compiled files, the brief, this script, the ZIP.
EXCLUDE_FILES = {".env", "make_zip.py", "DOCKER_REDIS_GUIDE.md", ZIP_PATH.name}
EXCLUDE_SUFFIXES = {".pyc", ".db", ".sqlite", ".sqlite3", ".docx", ".zip", ".log"}


def skip(path):
    """WHAT: decide whether a file stays out of the ZIP.
    HOW : true if any parent folder, the file name or the extension is excluded."""
    rel = path.relative_to(ROOT)
    return (any(part in EXCLUDE_DIRS for part in rel.parts[:-1])
            or path.name in EXCLUDE_FILES
            or path.suffix.lower() in EXCLUDE_SUFFIXES)


def main():
    """WHAT: create the ZIP and print what went in.
    HOW : delete an old ZIP, write each kept file as PROJECT_NAME/<relative path>."""
    ZIP_PATH.unlink(missing_ok=True)
    count = 0
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as z:
        for path in sorted(ROOT.rglob("*")):
            if path.is_file() and not skip(path):
                z.write(path, Path(PROJECT_NAME) / path.relative_to(ROOT))
                count += 1
    print(f"Created {ZIP_PATH.name} with {count} files (single root folder: {PROJECT_NAME}/)")


if __name__ == "__main__":
    main()
