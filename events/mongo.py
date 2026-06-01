"""
Capa de acceso a MongoDB (Atlas) vía pymongo.

Aquí vive el lado NoSQL de la persistencia políglota: los documentos de eventos
(esquema flexible por tipo) y las inscripciones. PostgreSQL guarda lo relacional
y agregado; MongoDB guarda lo operacional y flexible.

Se usa pymongo directo (sin ODM) para que el modelo de documentos quede explícito
y sin capas mágicas — encaja con la sustentación del proyecto.
"""

from datetime import datetime, timezone as _tz

from bson import ObjectId
from bson.errors import InvalidId
from django.conf import settings
from django.utils import timezone
from pymongo import MongoClient, ASCENDING

from .constants import EventStatus, EventType, RegistrationStatus

_TYPE_LABELS = dict(EventType.choices)
_STATUS_LABELS = dict(EventStatus.choices)
_REG_STATUS_LABELS = dict(RegistrationStatus.choices)

_client = None


def get_client():
    global _client
    if _client is None:
        # serverSelectionTimeoutMS bajo: si Mongo no está configurado, falla
        # rápido con un error claro en vez de colgarse ~30s (el default).
        _client = MongoClient(
            settings.MONGODB_URI,
            tz_aware=True,
            tzinfo=_tz.utc,
            serverSelectionTimeoutMS=3000,
        )
    return _client


def get_db():
    return get_client()[settings.MONGODB_DB]


def events_col():
    return get_db()["events"]


def registrations_col():
    return get_db()["event_registrations"]


def ensure_indexes():
    """Índices idempotentes. Se llama al arrancar (apps.ready)."""
    events_col().create_index([("code", ASCENDING)], unique=True)
    events_col().create_index([("organizer_username", ASCENDING)])
    events_col().create_index([("type", ASCENDING)])
    events_col().create_index([("status", ASCENDING)])
    registrations_col().create_index([("student_username", ASCENDING)])
    registrations_col().create_index([("event_id", ASCENDING)])


# ---------------------------------------------------------------------------
# Normalización de documentos para las plantillas
# ---------------------------------------------------------------------------
def _normalize_event(doc):
    if doc is None:
        return None
    doc["id"] = str(doc["_id"])
    doc["available_spots"] = max(0, doc.get("max_attendees", 0) - doc.get("current_attendees", 0))
    doc["has_available_spots"] = doc["available_spots"] > 0
    doc["type_label"] = _TYPE_LABELS.get(doc.get("type"), doc.get("type"))
    doc["status_label"] = _STATUS_LABELS.get(doc.get("status"), doc.get("status"))
    return doc


def _normalize_registration(doc):
    if doc is None:
        return None
    doc["id"] = str(doc["_id"])
    doc["status_label"] = _REG_STATUS_LABELS.get(doc.get("status"), doc.get("status"))
    return doc


def _oid(value):
    """Convierte un str a ObjectId tolerando ids inválidos."""
    try:
        return ObjectId(value)
    except (InvalidId, TypeError):
        return None


# ---------------------------------------------------------------------------
# EVENTOS
# ---------------------------------------------------------------------------
def create_event(data):
    """Inserta un evento. `data` ya viene armado por el servicio."""
    data.setdefault("current_attendees", 0)
    data.setdefault("status", EventStatus.UPCOMING)
    data.setdefault("created_at", timezone.now())
    result = events_col().insert_one(data)
    data["_id"] = result.inserted_id
    return _normalize_event(data)


def find_event_by_id(event_id):
    oid = _oid(event_id)
    if oid is None:
        return None
    return _normalize_event(events_col().find_one({"_id": oid}))


def find_event_by_code(code):
    return _normalize_event(events_col().find_one({"code": code}))


def find_all_active():
    cursor = events_col().find(
        {"status": {"$in": [EventStatus.UPCOMING, EventStatus.ONGOING]}}
    ).sort("start_datetime", ASCENDING)
    return [_normalize_event(d) for d in cursor]


def filter_events(event_type=None, status=None):
    query = {}
    if event_type:
        query["type"] = event_type
    if status:
        query["status"] = status
    if not query:
        return find_all_active()
    cursor = events_col().find(query).sort("start_datetime", ASCENDING)
    return [_normalize_event(d) for d in cursor]


def find_by_organizer(username):
    cursor = events_col().find({"organizer_username": username}).sort("start_datetime", ASCENDING)
    return [_normalize_event(d) for d in cursor]


def increment_attendees(event_id, delta):
    """Suma delta a current_attendees sin bajar de 0. Devuelve el doc actualizado."""
    oid = _oid(event_id)
    event = events_col().find_one({"_id": oid})
    if event is None:
        return None
    new_value = max(0, event.get("current_attendees", 0) + delta)
    events_col().update_one({"_id": oid}, {"$set": {"current_attendees": new_value}})
    event["current_attendees"] = new_value
    return _normalize_event(event)


def count_events():
    return events_col().count_documents({})


# ---------------------------------------------------------------------------
# INSCRIPCIONES
# ---------------------------------------------------------------------------
def create_registration(data):
    data.setdefault("status", "ACTIVE")
    data.setdefault("registration_date", timezone.now())
    data.setdefault("cancellation_date", None)
    result = registrations_col().insert_one(data)
    data["_id"] = result.inserted_id
    return _normalize_registration(data)


def find_registrations_by_student(username):
    cursor = registrations_col().find({"student_username": username})
    return [_normalize_registration(d) for d in cursor]


def find_active_attendees(event_id):
    cursor = registrations_col().find({"event_id": event_id, "status": "ACTIVE"})
    return [_normalize_registration(d) for d in cursor]


def find_registration(event_id, username):
    return _normalize_registration(
        registrations_col().find_one({"event_id": event_id, "student_username": username})
    )


def exists_active_registration(event_id, username):
    return registrations_col().count_documents(
        {"event_id": event_id, "student_username": username, "status": "ACTIVE"}
    ) > 0


def cancel_registration(event_id, username):
    registrations_col().update_one(
        {"event_id": event_id, "student_username": username},
        {"$set": {"status": "CANCELLED", "cancellation_date": timezone.now()}},
    )
