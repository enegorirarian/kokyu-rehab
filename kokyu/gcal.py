"""Google Calendar API client."""
import os
from datetime import datetime, timedelta

import pytz
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from kokyu import CREDENTIALS_DIR

SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]
CREDENTIALS_FILE = os.path.join(CREDENTIALS_DIR, "credentials.json")
TOKEN_FILE = os.path.join(CREDENTIALS_DIR, "token.json")
TZ = pytz.timezone("Asia/Tokyo")


def get_calendar_service():
    creds = None

    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CREDENTIALS_FILE):
                raise FileNotFoundError(
                    f"認証ファイルが見つかりません: {CREDENTIALS_FILE}\n"
                    "Google Cloud Console から credentials.json をダウンロードして\n"
                    "credentials/ フォルダに置いてください。"
                )
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)

        os.makedirs(CREDENTIALS_DIR, exist_ok=True)
        with open(TOKEN_FILE, "w") as f:
            f.write(creds.to_json())

    return build("calendar", "v3", credentials=creds)


def _fetch_events(start: datetime, end: datetime) -> list:
    service = get_calendar_service()
    result = (
        service.events()
        .list(
            calendarId="primary",
            timeMin=start.isoformat(),
            timeMax=end.isoformat(),
            singleEvents=True,
            orderBy="startTime",
        )
        .execute()
    )
    return result.get("items", [])


def get_today_events() -> list:
    now = datetime.now(TZ)
    return _fetch_events(
        now.replace(hour=0, minute=0, second=0, microsecond=0),
        now.replace(hour=23, minute=59, second=59, microsecond=0),
    )


def get_tomorrow_events() -> list:
    tomorrow = datetime.now(TZ) + timedelta(days=1)
    return _fetch_events(
        tomorrow.replace(hour=0, minute=0, second=0, microsecond=0),
        tomorrow.replace(hour=23, minute=59, second=59, microsecond=0),
    )


def get_upcoming_events(minutes: int = 15) -> list:
    now = datetime.now(TZ)
    return _fetch_events(now, now + timedelta(minutes=minutes))
