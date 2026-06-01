"""
Estadísticas agregadas de eventos (PostgreSQL, tabla up_event_statistics).

NO es transaccional: se sincroniza con los datos operacionales que viven en
MongoDB. Se actualiza de forma síncrona en cada inscripción / cancelación.
"""

from django.db import models
from django.utils import timezone


class EventStatistics(models.Model):
    event_code = models.CharField(max_length=50, unique=True)
    event_title = models.CharField(max_length=150)
    max_capacity = models.IntegerField()
    total_enrolled = models.IntegerField(default=0)
    total_cancellations = models.IntegerField(default=0)
    total_attended = models.IntegerField(default=0)
    occupancy_percentage = models.DecimalField(
        max_digits=5, decimal_places=2, default=0
    )
    last_updated = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "up_event_statistics"
        verbose_name_plural = "Event statistics"

    def recalculate_occupancy(self):
        if self.max_capacity and self.max_capacity > 0:
            self.occupancy_percentage = round(
                (self.total_enrolled / self.max_capacity) * 100, 2
            )
        else:
            self.occupancy_percentage = 0
        self.last_updated = timezone.now()

    def __str__(self):
        return f"{self.event_code} ({self.total_enrolled}/{self.max_capacity})"
