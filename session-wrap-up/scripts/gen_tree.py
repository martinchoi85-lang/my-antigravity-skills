#!/usr/bin/env python3
"""Generate a Markdown project tree (structure.md).

Uses `git ls-files` (tracked + untracked, honoring .gitignore) when the root is
inside a git repo; otherwise walks the filesystem. Build outputs and dependency
folders are always excluded. Standard library only.

Usage:
  python gen_tree.py <project_root> [--out PATH] [--depth N] [--exclude NAME ...]
"""
import argparse
import os
import subprocess
import sys
from datetime import datetime

DEFAULT_EXCLUDES = {
    ".git", "node_modules", "build", "dist", "out", "target", "coverage",
    ".gradle", ".idea", ".vscode", ".dart_tool", "Pods", "DerivedData",
    "__pycache__", ".venv", "venv", ".next", ".homeybuild", ".cxx",
}


def git_files(root):
    try:
        result = subprocess.run(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=root, capture_output=True, check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    paths = result.stdout.decode("utf-8", errors="replace").split("\0")
    return [p for p in paths if p]


def walk_files(root, excludes):
    paths = []
    for current, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in excludes]
        rel = os.path.relpath(current, root)
        for name in files:
            path = name if rel == "." else os.path.join(rel, name)
            paths.append(path.replace(os.sep, "/"))
    return paths


def build_tree(paths, excludes):
    tree = {}
    for path in paths:
        parts = path.split("/")
        if any(part in excludes for part in parts[:-1]):
            continue
        node = tree
        for part in parts[:-1]:
            node = node.setdefault(part + "/", {})
        node[parts[-1]] = None
    return tree


def count_files(node):
    return sum(1 if child is None else count_files(child) for child in node.values())


def render(node, prefix, level, depth, lines):
    items = sorted(node.items(), key=lambda kv: (kv[1] is None, kv[0].lower()))
    for index, (name, child) in enumerate(items):
        last = index == len(items) - 1
        branch = "└── " if last else "├── "
        if child is None:
            lines.append(prefix + branch + name)
        elif level + 1 >= depth:
            lines.append(f"{prefix}{branch}{name} ({count_files(child)} files)")
        else:
            lines.append(prefix + branch + name)
            render(child, prefix + ("    " if last else "│   "), level + 1, depth, lines)


def main():
    parser = argparse.ArgumentParser(description="Generate a Markdown project tree.")
    parser.add_argument("root", help="project root directory")
    parser.add_argument("--out", help="output file (default: print to stdout)")
    parser.add_argument("--depth", type=int, default=4,
                        help="max directory depth to expand (default: 4)")
    parser.add_argument("--exclude", nargs="*", default=[],
                        help="extra folder names to exclude")
    args = parser.parse_args()

    root = os.path.abspath(args.root)
    if not os.path.isdir(root):
        sys.exit(f"Not a directory: {root}")
    excludes = DEFAULT_EXCLUDES | set(args.exclude)

    paths = git_files(root)
    source = "git ls-files"
    if paths is None:
        paths = walk_files(root, excludes)
        source = "filesystem walk"

    lines = [os.path.basename(root) + "/"]
    render(build_tree(paths, excludes), "", 0, max(args.depth, 1), lines)

    content = (
        "# Project Structure\n\n"
        f"- Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
        f"- Source: {source}, depth {args.depth}\n\n"
        "```\n" + "\n".join(lines) + "\n```\n"
    )

    if args.out:
        out_dir = os.path.dirname(os.path.abspath(args.out))
        os.makedirs(out_dir, exist_ok=True)
        with open(args.out, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print(f"Wrote {args.out} ({len(paths)} files scanned)")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(content)


if __name__ == "__main__":
    main()
