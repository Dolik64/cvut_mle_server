#!/usr/bin/env python3
"""Compact project context export (read-only except for the output file)."""
from pathlib import Path
from collections import Counter
from fnmatch import fnmatchcase
import os
import re

# ========================= CONFIG =========================
ROOT_DIR = r"/home/jirkadolezal/Documents/CVUT OI/magistr/1 semestr/MLE/parkmaster"
OUTPUT_FILENAME = "folder_dump.txt"

# overview: backend/model + frontend logic, UI components as short outlines
# code: full source including UI, without tests/styles and minor configs
# full: also tests, styles, mocks and configs (still excludes secrets/build/data)
MODE = "overview"
MAX_FILE_SIZE_KB = 256
INCLUDE_TREE = True  # list files whose full content is omitted

EXCLUDED_DIR_NAMES = {
    ".git", ".idea", ".vscode", "__pycache__", ".next", ".cache",
    ".venv", "venv", "env", "node_modules", "build", "dist", "out",
    "coverage", ".pytest_cache", ".mypy_cache", ".ruff_cache",
    "fig", "photos", "plots", "data", "datasets", "test_data", "sketch", "tikz",
    "weights", "checkpoints",
}
EXCLUDED_FILES = {
    "basic_dump.py", "folder_dump.txt", ".nojekyll", ".DS_Store",
    "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "poetry.lock", "uv.lock",
}
# Keep these paths in the inventory, but never dump their contents.
LIST_ONLY_EXTS = {
    ".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico", ".pdf", ".svg",
    ".zip", ".7z", ".gz", ".tar", ".exe", ".dll", ".so", ".pyc",
    ".pt", ".pth", ".onnx", ".safetensors", ".npy", ".npz", ".pkl",
    ".onnx.data", ".data", ".bin", ".tflite", ".h5", ".hdf5", ".ckpt", ".joblib",
    ".docx", ".pptx", ".xlsx", ".odt", ".mp4", ".mov", ".mp3", ".wav", ".stl",
    ".csv", ".parquet", ".sqlite", ".db", ".aux", ".bbl", ".blg",
    ".log", ".toc", ".lof", ".lot", ".fls", ".fdb_latexmk", ".dvi", ".ps",
}
# These files have no content in overview/code mode, but remain in the file list.
MINOR_FILES = {
    ".prettierignore", ".prettierrc.json", ".gitignore", ".editorconfig",
    "postcss.config.mjs", "tailwind.config.ts", "tsconfig.json",
}
# Files to keep complete even in overview mode.
KEEP_FULL = {
    "frontend/src/components/driver/DriverWorkspace.tsx",
    "frontend/src/components/operator/OperatorWorkspace.tsx",
    # Add a path here when investigating a particular UI component.
}
# Exact paths or glob patterns. These override the selected mode, not safety exclusions.
FORCE_INCLUDE = set()  # e.g. {"frontend/src/components/driver/*.tsx", "model/tests/*"}
# ==========================================================


def excluded_file(path):
    name = path.name.lower()
    if path.name in EXCLUDED_FILES:
        return True
    if name.startswith('.env') and name not in {'.env.example', '.env.template', '.env.sample'}:
        return True
    if name in {'id_rsa', 'id_ed25519', 'id_ecdsa', 'credentials.json', 'secrets.json', '.npmrc', '.pypirc', '.netrc'}:
        return True
    if path.suffix.lower() in {'.pem', '.key', '.p12', '.pfx', '.kdbx'}:
        return True
    # Do not follow symlinks or special files outside the project.
    return path.is_symlink() or not path.is_file()


def file_size_label(path):
    try:
        size = path.stat().st_size
    except OSError:
        return 'size unavailable'
    for unit in ('B', 'KiB', 'MiB', 'GiB', 'TiB'):
        if size < 1024 or unit == 'TiB':
            return f'{size:.0f} {unit}' if unit == 'B' else f'{size:.1f} {unit}'
        size /= 1024


def content_mode(rel):
    p = Path(rel)
    name = p.name
    if MODE == 'full' or rel in KEEP_FULL or any(fnmatchcase(rel, pattern) for pattern in FORCE_INCLUDE):
        return 'full'
    if (
        any(part in {'test', 'tests', '__tests__', '__mocks__'} for part in p.parts)
        or name.startswith(('test_', 'vitest.', 'jest.', 'eslint.'))
        or re.search(r'\.(test|spec)\.[^.]+$', name)
        or name in MINOR_FILES
        or p.suffix.lower() in {'.css', '.scss', '.sass', '.less'}
    ):
        return 'listed'
    if MODE == 'overview':
        if 'mock' in p.parts and name == 'scenarios.ts':
            return 'listed'
        if p.suffix.lower() in {'.tsx', '.jsx'}:
            return 'outline'
    return 'full'


def iter_files(root, output):
    for dirname, dirs, names in os.walk(root, followlinks=False):
        directory = Path(dirname)
        dirs[:] = sorted(d for d in dirs if d not in EXCLUDED_DIR_NAMES
                         and not (directory / d).is_symlink())
        for name in sorted(names):
            path = directory / name
            rel = path.relative_to(root).as_posix()
            if path == output or path == Path(__file__).resolve():
                continue
            if not excluded_file(path):
                yield path, rel


def read_text(path):
    try:
        if path.stat().st_size > MAX_FILE_SIZE_KB * 1024:
            return None, 'too large'
        data = path.read_bytes()
        if len(data) > MAX_FILE_SIZE_KB * 1024:
            return None, 'too large'
        if b'\x00' in data:
            return None, 'binary'
        if any(c < 32 and c not in (9, 10, 12, 13) for c in data):
            return None, 'binary/control characters'
        try:
            return data.decode('utf-8-sig'), ''
        except UnicodeDecodeError:
            return None, 'not UTF-8'
    except OSError as exc:
        return None, f'read error: {exc}'


def ui_outline(text):
    """Navigation aid, not executable code or a complete semantic summary."""
    lines = text.splitlines()
    selected = []
    declaration = re.compile(
        r'^(?:export\s+|import\s+|(?:async\s+)?function\s+|'
        r'(?:interface|type|class|const|let|enum)\s+)'
    )
    for i, line in enumerate(lines, 1):
        # Top-level declarations only; no guessed descriptions of code behavior.
        if declaration.match(line):
            selected.append(f'L{i}: {line.rstrip()}')
    return f'[UI outline only; original {len(lines)} lines; implementation omitted]\n' + '\n'.join(selected)


def render_content(rel, text, mode):
    if mode == 'outline':
        return ui_outline(text)
    # Preserve source formatting for accurate code review.
    return text.rstrip('\n')


def main():
    if MODE not in {'overview', 'code', 'full'}:
        raise ValueError(f'Unknown MODE: {MODE}')
    root = Path(ROOT_DIR).expanduser().resolve()
    if not root.is_dir():
        raise SystemExit(f'Folder not found: {root}')
    output = root / OUTPUT_FILENAME
    if output.is_symlink():
        raise SystemExit(f'Refusing to overwrite symlink: {output}')

    records = []
    counts = Counter()
    for path, rel in iter_files(root, output):
        # Apply metadata-only rules before FORCE_INCLUDE and all content modes.
        if path.suffix.lower() in LIST_ONLY_EXTS or path.name.lower().endswith('.onnx.data'):
            records.append((rel, f'content omitted; {file_size_label(path)}', None))
            counts['metadata_only'] += 1
            continue
        mode = content_mode(rel)
        if mode == 'listed':
            records.append((rel, 'listed only', None))
            counts['listed'] += 1
            continue
        text, note = read_text(path)
        if text is None:
            records.append((rel, f'{note}; {file_size_label(path)}', None))
            counts['skipped'] += 1
            continue
        content = render_content(rel, text, mode)
        records.append((rel, mode, content))
        counts[mode] += 1

    with output.open('w', encoding='utf-8', newline='\n') as f:
        f.write(f'PROJECT: {root.name} | MODE: {MODE}\n')
        f.write('Listed/outline files are not included in full. Binary/assets and other metadata-only files are listed without contents. Secrets and excluded directories are omitted.\n')
        if INCLUDE_TREE:
            f.write('\nFILES (relative paths):\n')
            for rel, mode, _ in records:
                # Full paths already occur in content headers; list only omitted/outline ones.
                if mode != 'full':
                    f.write(f'{rel} [{mode}]\n')
            f.write('Full files follow below.\n')
        for rel, mode, content in records:
            if content is not None:
                f.write(f'\n=== {rel} ===\n{content}\n')
        f.write(f'\nSUMMARY: {dict(counts)}\n')

    with output.open(encoding='utf-8') as f:
        lines = sum(1 for _ in f)
    print(f'Dump: {output}')
    print(f'{lines:,} lines | {output.stat().st_size / 1024:.1f} KiB | {dict(counts)}')


if __name__ == '__main__':
    main()
