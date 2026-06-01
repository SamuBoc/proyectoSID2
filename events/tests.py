"""
Test del flujo central de eventos (persistencia políglota).

Usa MongoDB en memoria (mongomock) para no depender de Atlas, y la BD de test de
Django (SQLite) para EventStatistics. Verifica que Mongo y PostgreSQL se mantienen
sincronizados al inscribir y cancelar.
"""

from datetime import timedelta

import mongomock
from django.test import TestCase
from django.utils import timezone

from accounts.models import User, UserRole
from events import mongo, reports, services
from events.constants import EventType
from events.models import EventStatistics


class EventFlowTest(TestCase):
    def setUp(self):
        # Inyecta un Mongo en memoria
        mongo._client = mongomock.MongoClient()
        mongo.events_col().delete_many({})
        mongo.registrations_col().delete_many({})

        self.student = User.objects.create(
            username="juan.test", role=UserRole.STUDENT,
            student_institutional_id="2001",
        )
        self.student.set_password("clave123")
        self.student.save()

    def tearDown(self):
        mongo._client = None

    def _make_talk(self):
        data = {
            "title": "Charla IA", "description": "demo", "type": EventType.TALK,
            "start_datetime": timezone.now() + timedelta(days=5),
            "end_datetime": timezone.now() + timedelta(days=5, hours=2),
            "location": "Auditorio", "max_attendees": 3,
            "talk_details": {"speaker_name": "Dra. X", "related_links": []},
            "workshop_details": None, "tournament_details": None,
            "volunteering_details": None, "other_details": None,
        }
        return services.create_event(data, "prof.test")

    def test_create_event_creates_stats(self):
        ev = self._make_talk()
        self.assertTrue(ev["code"].startswith("EVT-"))
        self.assertTrue(EventStatistics.objects.filter(event_code=ev["code"]).exists())

    def test_enroll_syncs_mongo_and_postgres(self):
        ev = self._make_talk()
        services.enroll(ev["id"], self.student)

        ev2 = mongo.find_event_by_id(ev["id"])
        stats = EventStatistics.objects.get(event_code=ev["code"])
        self.assertEqual(ev2["current_attendees"], 1)          # MongoDB
        self.assertEqual(stats.total_enrolled, 1)              # PostgreSQL
        self.assertEqual(float(stats.occupancy_percentage), 33.33)

    def test_duplicate_enroll_blocked(self):
        ev = self._make_talk()
        services.enroll(ev["id"], self.student)
        with self.assertRaises(services.BusinessError):
            services.enroll(ev["id"], self.student)

    def test_cancel_releases_spot(self):
        ev = self._make_talk()
        services.enroll(ev["id"], self.student)
        services.cancel(ev["id"], self.student)

        ev2 = mongo.find_event_by_id(ev["id"])
        stats = EventStatistics.objects.get(event_code=ev["code"])
        self.assertEqual(ev2["current_attendees"], 0)
        self.assertEqual(stats.total_enrolled, 0)
        self.assertEqual(stats.total_cancellations, 1)

    def test_reports_run(self):
        ev = self._make_talk()
        services.enroll(ev["id"], self.student)

        rows, totals = reports.occupancy_report()
        self.assertEqual(totals["enrolled"], 1)
        by_type = reports.participation_by_type_report()
        self.assertEqual(by_type[0]["type"], EventType.TALK)
        self.assertEqual(by_type[0]["enrolled"], 1)
