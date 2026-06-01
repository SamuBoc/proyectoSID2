"""
Lógica de negocio de eventos e inscripciones.

Orquesta las DOS persistencias:
- MongoDB  -> documentos operacionales (eventos, inscripciones)  [events.mongo]
- PostgreSQL -> estadísticas agregadas (up_event_statistics)     [EventStatistics]
                + validaciones contra la BD institucional         [institutional]
"""

from django.db import transaction
from django.utils import timezone
from pymongo.errors import DuplicateKeyError

from institutional.services import has_passed_subject
from . import mongo
from .constants import EventStatus, EventType
from .models import EventStatistics


class BusinessError(Exception):
    """Error de regla de negocio mostrable al usuario."""


# ---------------------------------------------------------------------------
# Creación de eventos
# ---------------------------------------------------------------------------
def generate_event_code():
    """Genera EVT-AAAA-NNN consecutivo por año (a partir de las estadísticas)."""
    year = timezone.now().year
    prefix = f"EVT-{year}-"
    count = EventStatistics.objects.filter(event_code__startswith=prefix).count()
    return f"{prefix}{count + 1:03d}"


def create_event(data, organizer_username):
    """
    `data` es un dict ya validado por el form con:
    title, description, type, start_datetime, end_datetime, location,
    max_attendees y el bloque de detalles por tipo.
    """
    if data["start_datetime"] < timezone.now():
        raise BusinessError("La fecha del evento no puede ser en el pasado.")
    if data["max_attendees"] <= 0:
        raise BusinessError("El número de cupos debe ser mayor que cero.")

    # Reintenta si el código generado choca (concurrencia)
    for _ in range(5):
        code = generate_event_code()
        doc = {
            "code": code,
            "title": data["title"],
            "description": data["description"],
            "type": data["type"],
            "start_datetime": data["start_datetime"],
            "end_datetime": data["end_datetime"],
            "location": data["location"],
            "max_attendees": data["max_attendees"],
            "current_attendees": 0,
            "status": EventStatus.UPCOMING,
            "organizer_username": organizer_username,
            "workshop_details": data.get("workshop_details"),
            "talk_details": data.get("talk_details"),
            "tournament_details": data.get("tournament_details"),
            "volunteering_details": data.get("volunteering_details"),
            "other_details": data.get("other_details"),
        }
        try:
            event = mongo.create_event(doc)
            break
        except DuplicateKeyError:
            continue
    else:
        raise BusinessError("No se pudo generar un código único para el evento.")

    # Estadística inicial en PostgreSQL
    EventStatistics.objects.create(
        event_code=event["code"],
        event_title=event["title"],
        max_capacity=event["max_attendees"],
    )
    return event


# ---------------------------------------------------------------------------
# Inscripción / cancelación
# ---------------------------------------------------------------------------
def enroll(event_id, user):
    event = mongo.find_event_by_id(event_id)
    if event is None:
        raise BusinessError("Evento no encontrado.")

    if not event["has_available_spots"]:
        raise BusinessError("No hay cupos disponibles para este evento.")

    if mongo.exists_active_registration(event_id, user.username):
        raise BusinessError("Ya estás inscrito en este evento.")

    _validate_by_event_type(event, user)

    mongo.create_registration({
        "event_id": event["id"],
        "event_code": event["code"],
        "event_title": event["title"],
        "student_username": user.username,
        "student_institutional_id": user.student_institutional_id,
    })

    mongo.increment_attendees(event_id, +1)
    _update_statistics(event["code"], enrolled_delta=1, cancellation_delta=0)


def cancel(event_id, user):
    reg = mongo.find_registration(event_id, user.username)
    if reg is None:
        raise BusinessError("No se encontró la inscripción.")
    if reg["status"] == "CANCELLED":
        raise BusinessError("La inscripción ya fue cancelada.")

    mongo.cancel_registration(event_id, user.username)
    event = mongo.increment_attendees(event_id, -1)
    code = event["code"] if event else reg["event_code"]
    _update_statistics(code, enrolled_delta=-1, cancellation_delta=1)


def _validate_by_event_type(event, user):
    etype = event["type"]

    if etype == EventType.WORKSHOP:
        details = event.get("workshop_details") or {}
        prereq_code = details.get("prerequisite_subject_code")
        if prereq_code:
            if not has_passed_subject(user.student_institutional_id, prereq_code):
                name = details.get("prerequisite_subject_name") or prereq_code
                raise BusinessError(
                    f"No cumples el prerequisito: debes haber aprobado {name}."
                )

    elif etype == EventType.TOURNAMENT:
        # Traslape de horario con otro torneo activo del estudiante
        for other in mongo.find_registrations_by_student(user.username):
            if other["status"] != "ACTIVE":
                continue
            other_event = mongo.find_event_by_id(other["event_id"])
            if (other_event and other_event["type"] == EventType.TOURNAMENT
                    and _has_time_overlap(event, other_event)):
                raise BusinessError(
                    "Ya estás inscrito en otro torneo con horario que se traslapa: "
                    f"{other_event['title']}."
                )

    elif etype == EventType.VOLUNTEERING:
        # La validación de horas mínimas depende del modelo de horas del equipo.
        # Por ahora solo se verifica disponibilidad de cupo (ya hecho arriba).
        pass

    # TALK / OTHER: solo disponibilidad de cupos.


def _has_time_overlap(a, b):
    return a["start_datetime"] < b["end_datetime"] and b["start_datetime"] < a["end_datetime"]


@transaction.atomic
def _update_statistics(event_code, enrolled_delta, cancellation_delta):
    try:
        stats = EventStatistics.objects.select_for_update().get(event_code=event_code)
    except EventStatistics.DoesNotExist:
        return
    stats.total_enrolled = max(0, stats.total_enrolled + enrolled_delta)
    stats.total_cancellations += cancellation_delta
    stats.recalculate_occupancy()
    stats.save()
