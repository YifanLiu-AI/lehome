from __future__ import annotations

import sys

from .commands import COMMANDS, run_named_command
from .doctor import format_doctor_report, format_status

MENU_CHOICES = {
    str(i): (name, spec.description)
    for i, (name, spec) in enumerate(COMMANDS.items(), start=1)
}
MENU_CHOICES["9"] = ("doctor", "准备脚本目录并显示详细路径")
MENU_CHOICES["s"] = ("status", "查看比赛目录和训练配置")


def _print_menu() -> None:
    print()
    print("LeHome CLI")
    print("=========")
    for key, (_, description) in MENU_CHOICES.items():
        print(f"{key}. {description}")
    print("0. 退出")
    print("初次使用推荐输入 s，检查当前目录。")
    print()


def _pause() -> None:
    if sys.stdin.isatty() and sys.stdout.isatty():
        try:
            input("按回车返回超级菜单...")
        except EOFError:
            pass


def run_super_menu() -> int:
    while True:
        try:
            _print_menu()
            choice = input("请选择: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0

        if choice in {"0", "", "q", "quit", "exit"}:
            return 0

        if choice in {"9", "s"}:
            print()
            print(format_status()[0] if choice == "s" else format_doctor_report())
            print()
            _pause()
            continue

        item = MENU_CHOICES.get(choice)
        if item is None:
            print("无效选项，请重新输入。")
            continue

        command_name, description = item
        print()
        print(f">>> {description}")
        exit_code = run_named_command(command_name, [])
        print(f">>> 退出码: {exit_code}")
        print()
        _pause()
