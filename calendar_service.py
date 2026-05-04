"""
📅 Google Calendar сервисі
Google Calendar API арқылы іс-шараларды оқу
"""

import os
import logging
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


class CalendarService:
    """Google Calendar-мен жұмыс істеу класы"""

    def __init__(self):
        self.service = None
        self._init_service()

    def _init_service(self):
        """Google Calendar API-ді инициализациялау"""
        try:
            from google.oauth2.credentials import Credentials
            from google_auth_oauthlib.flow import InstalledAppFlow
            from google.auth.transport.requests import Request
            from googleapiclient.discovery import build
            import pickle

            SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]
            creds = None

            # Token файлы бар болса, жүктеу
            if os.path.exists("token.pickle"):
                with open("token.pickle", "rb") as token:
                    creds = pickle.load(token)

            # Token жоқ немесе мерзімі өткен болса, жаңарту
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    if not os.path.exists("credentials.json"):
                        logger.warning(
                            "⚠️ credentials.json табылмады. "
                            "Google Calendar өшірілген режимде жұмыс істейді."
                        )
                        self.service = None
                        return

                    flow = InstalledAppFlow.from_client_secrets_file(
                        "credentials.json", SCOPES
                    )
                    creds = flow.run_local_server(port=0)

                with open("token.pickle", "wb") as token:
                    pickle.dump(creds, token)

            self.service = build("calendar", "v3", credentials=creds)
            logger.info("✅ Google Calendar қосылды")

        except ImportError:
            logger.warning("⚠️ google-api-python-client орнатылмаған. Демо режим.")
            self.service = None
        except Exception as e:
            logger.error(f"❌ Google Calendar қатесі: {e}")
            self.service = None

    def get_today_events(self) -> List[Dict]:
        """Бүгінгі іс-шараларды алу"""
        now = datetime.now(timezone.utc)
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(days=1)
        return self._get_events(start, end)

    def get_upcoming_events(self, days: int = 7) -> List[Dict]:
        """Алдағы N күндегі іс-шараларды алу"""
        start = datetime.now(timezone.utc)
        end = start + timedelta(days=days)
        return self._get_events(start, end)

    def get_past_events(self, days: int = 3) -> List[Dict]:
        """Өткен N күндегі іс-шараларды алу"""
        end = datetime.now(timezone.utc)
        start = end - timedelta(days=days)
        return self._get_events(start, end)

    def _get_events(self, start: datetime, end: datetime) -> List[Dict]:
        """Берілген уақыт аралығындағы іс-шараларды алу"""
        if self.service is None:
            return self._get_demo_events(start, end)

        try:
            events_result = (
                self.service.events()
                .list(
                    calendarId="primary",
                    timeMin=start.isoformat(),
                    timeMax=end.isoformat(),
                    maxResults=20,
                    singleEvents=True,
                    orderBy="startTime",
                )
                .execute()
            )
            raw_events = events_result.get("items", [])
            return self._parse_events(raw_events)

        except Exception as e:
            logger.error(f"❌ Іс-шараларды алу қатесі: {e}")
            return self._get_demo_events(start, end)

    def _parse_events(self, raw_events: list) -> List[Dict]:
        """Google Calendar іс-шараларын стандарт форматқа айналдыру"""
        parsed = []
        for event in raw_events:
            start = event.get("start", {})
            start_str = start.get("dateTime", start.get("date", ""))

            # Уақытты форматтау
            try:
                if "T" in start_str:
                    dt = datetime.fromisoformat(start_str.replace("Z", "+00:00"))
                    formatted_start = dt.strftime("%d.%m %H:%M")
                else:
                    dt = datetime.strptime(start_str, "%Y-%m-%d")
                    formatted_start = dt.strftime("%d.%m (бүкіл күн)")
            except Exception:
                formatted_start = start_str

            parsed.append({
                "title": event.get("summary", "Атаусыз іс-шара"),
                "start": formatted_start,
                "description": event.get("description", ""),
                "location": event.get("location", ""),
                "id": event.get("id", ""),
            })
        return parsed

    def _get_demo_events(self, start: datetime, end: datetime) -> List[Dict]:
        """
        Google Calendar жоқ болғанда демо деректер.
        Сізге credentials.json орнатқаннан кейін нақты деректер шығады.
        """
        today = datetime.now()
        demo_events = [
            {
                "title": "🎯 Демо: Таңертеңгі жоспар",
                "start": today.strftime("%d.%m 09:00"),
                "description": "credentials.json орнатыңыз — нақты кесте шығады",
                "location": "",
            },
            {
                "title": "📊 Демо: Кездесу",
                "start": today.strftime("%d.%m 14:00"),
                "description": "Бұл — демо іс-шара",
                "location": "Zoom",
            },
            {
                "title": "📚 Демо: Оқу",
                "start": (today + timedelta(days=1)).strftime("%d.%m 10:00"),
                "description": "Демо деректер",
                "location": "",
            },
        ]
        # Уақыт аралығына сәйкес сүзу
        days_range = int((end - start).days)
        return demo_events[:min(days_range + 1, len(demo_events))]
