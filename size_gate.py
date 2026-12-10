#!/usr/bin/env python3
"""提交前看有没有把大文件放进暂存区。只报告。"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def staged(repo: Path) -> list[str]:
    result = subprocess.run(
        ["git", "-c", "core.quotepath=false", "diff", "--cached", "--name-only", "--diff-filter=A"],
        cwd=repo,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "git 失败")
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def human(n: int) -> str:
    size = float(n)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{int(size)} B" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{n} B"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="暂存区里的新文件，超过上限就拦住。")
    parser.add_argument("repo", type=Path, nargs="?", default=Path("."))
    parser.add_argument("--max-mb", type=float, default=10)
    args = parser.parse_args(argv)
    repo = args.repo.expanduser().resolve()
    if not (repo / ".git").exists():
        print(f"不是 git 仓库：{repo}", file=sys.stderr)
        return 2
    try:
        names = staged(repo)
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    limit = int(args.max_mb * 1024 * 1024)
    big = []
    for name in names:
        path = repo / name
        if not path.is_file():
            continue
        size = path.stat().st_size
        if size > limit:
            big.append((size, name))
    sys.stdout.reconfigure(encoding="utf-8")
    if not big:
        print(f"暂存区里新增的文件都没有超过 {args.max_mb:g} MB。")
        return 0
    print(f"这 {len(big)} 个新文件超过 {args.max_mb:g} MB，先别提交：")
    for size, name in sorted(big, reverse=True):
        print(f"- {human(size):>10}  {name}")
    print()
    print("没有把它们移出暂存区。")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
