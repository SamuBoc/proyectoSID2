"""Crea los índices de MongoDB (idempotente). Requiere MONGODB_URI accesible."""

from django.core.management.base import BaseCommand

from events import mongo


class Command(BaseCommand):
    help = "Crea los índices de las colecciones de MongoDB (events, event_registrations)."

    def handle(self, *args, **options):
        mongo.ensure_indexes()
        self.stdout.write(self.style.SUCCESS("Índices de MongoDB creados/verificados."))
