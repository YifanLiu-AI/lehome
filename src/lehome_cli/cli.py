from __future__ import annotations

import sys
from typing import Optional, Sequence, TextIO

from . import __version__
from .commands import COMMANDS, run_named_command
from .doctor import format_doctor_report, format_status, format_version_report
from .menu import run_super_menu


def print_help(file: Optional[TextIO] = None) -> None:
    out = file or sys.stdout
    commands = [
        ("status", "查看比赛目录、训练配置和脚本是否齐全"),
        ("menu", "按数字选择任务"),
        ("doctor", "准备脚本目录并打印详细路径和版本"),
        ("version", "查看工具和脚本版本"),
        *((name, spec.description) for name, spec in COMMANDS.items()),
    ]
    print(f"LeHome CLI {__version__} · 比赛环境助手", file=out)
    print("用法  lehome [命令] [参数]", file=out)
    print("第一次使用请先运行 lehome status。直接运行 lehome 可打开菜单。", file=out)
    print("", file=out)
    for name, description in commands:
        print(f"  {name:<10} {description}", file=out)
    print("\n安装与下载脚本面向 Ubuntu 比赛机。", file=out)
    print('自定义工作目录示例  DATA_ROOT="$HOME/lehome-work" lehome doctor', file=out)


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)

    if not args:
        if sys.stdin.isatty() and sys.stdout.isatty():
            return run_super_menu()
        print_help()
        return 0

    first, rest = args[0], args[1:]

    if first in {"-h", "--help", "help"}:
        print_help()
        return 0
    if first in {"-V", "--version"}:
        print(format_version_report())
        return 0
    if first == "version":
        print(format_version_report())
        return 0
    if first == "status":
        if rest:
            print("用法  lehome status", file=sys.stderr)
            return 2
        message, code = format_status()
        print(message)
        return code
    if first == "doctor":
        print(format_doctor_report())
        return 0
    if first == "menu":
        return run_super_menu()
    if first in COMMANDS:
        return run_named_command(first, rest)
    if first.startswith("-"):
        return run_named_command("all", args)

    print(f"未知命令: {first}", file=sys.stderr)
    print_help(sys.stderr)
    return 2
