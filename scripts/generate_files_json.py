#!/usr/bin/env python3
"""Generate files.json from payflow codebase."""

import json
from pathlib import Path


def generate_files_json(source_dir: Path, output_file: Path):
    """Generate files.json from payflow codebase.

    Args:
        source_dir: Root directory of payflow codebase
        output_file: Output path for files.json
    """
    files = {}

    for py_file in source_dir.rglob("*.py"):
        if "scripts" in py_file.parts:
            continue
        rel_path = str(py_file.relative_to(source_dir))
        with open(py_file, 'r') as f:
            files[rel_path] = f.read()

    for md_file in source_dir.rglob("*.md"):
        if "scripts" in md_file.parts:
            continue
        rel_path = str(md_file.relative_to(source_dir))
        with open(md_file, 'r') as f:
            files[rel_path] = f.read()

    for txt_file in source_dir.rglob("*.txt"):
        if "scripts" in txt_file.parts:
            continue
        rel_path = str(txt_file.relative_to(source_dir))
        with open(txt_file, 'r') as f:
            files[rel_path] = f.read()

    toml_files = list(source_dir.glob("*.toml"))
    for toml_file in toml_files:
        rel_path = str(toml_file.relative_to(source_dir))
        with open(toml_file, 'r') as f:
            files[rel_path] = f.read()

    with open(output_file, 'w') as f:
        json.dump(files, f, ensure_ascii=False, indent=2)

    print(f"Generated {output_file}")
    print(f"Total files: {len(files)}")
    total_size = sum(len(content) for content in files.values())
    print(f"Total size: {total_size} bytes")


if __name__ == "__main__":
    source_dir = Path(__file__).parent.parent
    output_file = source_dir / "files.json"
    generate_files_json(source_dir, output_file)
