#!/usr/bin/env python3
"""
スケジュール管理CLI

使い方:
  python main.py             # インタラクティブモード
  python main.py おはよう    # 今日の予定を表示して終了
  python main.py 通知        # 通知デーモンをフォアグラウンドで起動
"""
import sys

from rich.console import Console
from rich.panel import Panel
from rich import box

console = Console()

# ── コマンドテーブル ──────────────────────────────────────────────────────────

COMMANDS: dict[str, str] = {
    "おはよう": "today",
    "ohayou": "today",
    "今日": "today",
    "today": "today",
    "明日": "tomorrow",
    "tomorrow": "tomorrow",
    "通知": "notify",
    "通知開始": "notify",
    "notify": "notify",
    "ヘルプ": "help",
    "help": "help",
    "h": "help",
    "終了": "exit",
    "exit": "exit",
    "quit": "exit",
    "q": "exit",
}

HELP_TEXT = """\
[bold cyan]コマンド一覧[/bold cyan]

  [green]おはよう[/green]  /  [green]今日[/green]    今日の予定を表示
  [green]明日[/green]              明日の予定を表示
  [green]通知[/green]              通知デーモン起動（15分前にアラート）
  [green]ヘルプ[/green]            このヘルプ
  [green]終了[/green]              終了
"""


# ── アクション ────────────────────────────────────────────────────────────────

def _show_today() -> None:
    from kokyu.gcal import get_today_events
    from kokyu.display import morning_greeting
    try:
        morning_greeting(get_today_events())
    except FileNotFoundError as exc:
        console.print(f"[red]{exc}[/red]")
    except Exception as exc:
        console.print(f"[red]エラー: {exc}[/red]")


def _show_tomorrow() -> None:
    from datetime import datetime, timedelta
    import pytz
    from kokyu.gcal import get_tomorrow_events
    from kokyu.display import show_day_schedule
    TZ = pytz.timezone("Asia/Tokyo")
    try:
        show_day_schedule(
            get_tomorrow_events(),
            label="明日の予定",
            target=datetime.now(TZ) + timedelta(days=1),
        )
    except Exception as exc:
        console.print(f"[red]エラー: {exc}[/red]")


def _start_notify() -> None:
    from kokyu.notifier import run_notification_daemon
    run_notification_daemon()


def _show_help() -> None:
    console.print(Panel(HELP_TEXT, box=box.ROUNDED, expand=False))


# ── ルーター ──────────────────────────────────────────────────────────────────

_ACTIONS = {
    "today": _show_today,
    "tomorrow": _show_tomorrow,
    "notify": _start_notify,
    "help": _show_help,
}


def handle(cmd: str) -> bool:
    """Return False if the user wants to exit."""
    action = COMMANDS.get(cmd.strip())
    if action == "exit":
        console.print("[dim]またね！[/dim]")
        return False
    if action in _ACTIONS:
        _ACTIONS[action]()
    elif cmd:
        console.print(
            f"[dim]不明なコマンド:[/dim] [yellow]{cmd}[/yellow]  "
            "[dim]（「ヘルプ」でコマンド一覧）[/dim]"
        )
    return True


# ── エントリーポイント ────────────────────────────────────────────────────────

def interactive() -> None:
    console.print(
        "\n[bold green]スケジュール管理[/bold green]  "
        "[dim]「ヘルプ」でコマンド一覧[/dim]\n"
    )
    try:
        import readline  # noqa: F401  – enables arrow-key history on Unix
    except ImportError:
        pass

    while True:
        try:
            cmd = input(">> ").strip()
        except (KeyboardInterrupt, EOFError):
            console.print("\n[dim]またね！[/dim]")
            break
        if not handle(cmd):
            break


def main() -> None:
    if len(sys.argv) > 1:
        cmd = " ".join(sys.argv[1:])
        handle(cmd)
    else:
        interactive()


if __name__ == "__main__":
    main()
