"""Terminal display using Rich."""
from datetime import datetime, timedelta

import pytz
from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()
TZ = pytz.timezone("Asia/Tokyo")
DAYS_JP = ["月", "火", "水", "木", "金", "土", "日"]


# ── event helpers ────────────────────────────────────────────────────────────

def is_all_day(event: dict) -> bool:
    return "date" in event["start"]


def get_event_start(event: dict) -> datetime:
    s = event["start"]
    if "dateTime" in s:
        return datetime.fromisoformat(s["dateTime"]).astimezone(TZ)
    d = s["date"]
    return datetime(int(d[:4]), int(d[5:7]), int(d[8:10]), tzinfo=TZ)


def get_event_end(event: dict) -> datetime:
    e = event.get("end", event["start"])
    if "dateTime" in e:
        return datetime.fromisoformat(e["dateTime"]).astimezone(TZ)
    d = e["date"]
    return datetime(int(d[:4]), int(d[5:7]), int(d[8:10]), tzinfo=TZ)


def format_time_range(event: dict) -> str:
    if is_all_day(event):
        return "終日"
    start = get_event_start(event)
    end = get_event_end(event)
    return f"{start.strftime('%H:%M')} - {end.strftime('%H:%M')}"


# ── schedule table ────────────────────────────────────────────────────────────

def _build_table(events: list, title: str, now: datetime) -> Table:
    table = Table(
        box=box.ROUNDED,
        show_header=True,
        header_style="bold cyan",
        title=title,
        title_style="bold white",
        padding=(0, 1),
    )
    table.add_column("時間", style="cyan", width=16, no_wrap=True)
    table.add_column("予定", min_width=28)
    table.add_column("場所", style="dim", min_width=10)

    for event in events:
        time_str = format_time_range(event)
        name = event.get("summary", "(タイトルなし)")
        location = event.get("location", "")

        if not is_all_day(event):
            start = get_event_start(event)
            end = get_event_end(event)
            if end < now:
                row_style = "dim"
                name = f"[dim]{name}[/dim]"
            elif start <= now <= end:
                row_style = ""
                name = f"[bold green]▶ {name}[/bold green]"
            else:
                row_style = ""
        else:
            row_style = ""

        table.add_row(time_str, name, location, style=row_style)

    return table


# ── public display functions ──────────────────────────────────────────────────

def morning_greeting(events: list) -> None:
    now = datetime.now(TZ)
    weekday = DAYS_JP[now.weekday()]
    date_str = now.strftime(f"%Y年%m月%d日（{weekday}）")

    console.print()
    console.print(
        Panel(
            f"[bold yellow]おはようございます！[/bold yellow]\n[dim]{date_str}[/dim]",
            style="bold green",
            box=box.DOUBLE_EDGE,
            expand=False,
        )
    )

    if not events:
        console.print("[dim]  今日は予定がありません。ゆっくりどうぞ！[/dim]\n")
        return

    table = _build_table(events, f"今日の予定  {len(events)} 件", now)
    console.print(table)
    console.print()


def show_day_schedule(events: list, label: str, target: datetime) -> None:
    now = datetime.now(TZ)
    weekday = DAYS_JP[target.weekday()]
    date_str = target.strftime(f"%Y年%m月%d日（{weekday}）")

    console.print()
    if not events:
        console.print(f"[dim]{date_str} は予定がありません。[/dim]\n")
        return

    table = _build_table(events, f"{label}  {len(events)} 件  — {date_str}", now)
    console.print(table)
    console.print()


def notify_event(event: dict) -> None:
    start = get_event_start(event)
    now = datetime.now(TZ)
    mins = max(0, int((start - now).total_seconds() / 60))
    name = event.get("summary", "(タイトルなし)")
    location = event.get("location", "")
    loc_str = f"  @  {location}" if location else ""

    console.print()
    console.print(
        Panel(
            f"[bold yellow]⏰  もうすぐ予定があります！[/bold yellow]\n"
            f"[bold white]{name}[/bold white]{loc_str}\n"
            f"[cyan]{format_time_range(event)}[/cyan]  "
            f"[dim]（あと約 {mins} 分）[/dim]",
            style="yellow",
            box=box.ROUNDED,
            expand=False,
        )
    )
