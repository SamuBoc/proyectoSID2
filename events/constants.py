"""Constantes/enumeraciones de eventos (espejo de los enums Java)."""

from django.db import models


class EventType(models.TextChoices):
    WORKSHOP = "WORKSHOP", "Taller"
    TALK = "TALK", "Charla"
    TOURNAMENT = "TOURNAMENT", "Torneo deportivo"
    VOLUNTEERING = "VOLUNTEERING", "Voluntariado"
    OTHER = "OTHER", "Otro"


class EventStatus(models.TextChoices):
    UPCOMING = "UPCOMING", "Próximo"
    ONGOING = "ONGOING", "En curso"
    FINISHED = "FINISHED", "Finalizado"
    CANCELLED = "CANCELLED", "Cancelado"


class RegistrationStatus(models.TextChoices):
    ACTIVE = "ACTIVE", "Activa"
    CANCELLED = "CANCELLED", "Cancelada"
