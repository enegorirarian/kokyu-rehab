"""Background notification daemon."""
import time
from datetime import datetime

import pytz

from kokyu.display import console, notify_event
from kokyu.gcal import get_upcoming_events

TZ = pytz.timezone("Asia/Tokyo")


def run_notification_daemon(
    check_interval: int = 60,
    notify_before_minutes: int = 15,
) -> None:
    """
    Run a foreground loop that prints a Rich panel when an event is about
    to start.  Designed to run in a dedicated terminal / tmux pane.

    Args:
        check_interval: Seconds between calendar polls.
        notify_before_minutes: How many minutes ahead to alert.
    """
    notified: set[str] = set()

    console.print(
        f"\n[bold green]通知デーモン起動中[/bold green]  "
        f"[dim]{notify_before_minutes} 分前に通知します。"
        f"Ctrl+C で停止。[/dim]\n"
    )

    while True:
        try:
            events = get_upcoming_events(minutes=notify_before_minutes)
            for event in events:
                eid = event["id"]
                if eid not in notified:
                    notified.add(eid)
                    notify_event(event)

            # Periodically clear stale IDs so the set doesn't grow forever.
            # Keep only events whose start is still in the future.
            if len(notified) > 200:
                notified.clear()

            time.sleep(check_interval)

        except KeyboardInterrupt:
            console.print("\n[dim]通知を停止しました。[/dim]")
            break
        except Exception as exc:
            console.print(f"[red]通知エラー: {exc}[/red]")
            time.sleep(check_interval)
