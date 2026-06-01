from django.contrib import admin

from .models import EventStatistics


@admin.register(EventStatistics)
class EventStatisticsAdmin(admin.ModelAdmin):
    list_display = ("event_code", "event_title", "total_enrolled",
                    "total_cancellations", "occupancy_percentage")
    search_fields = ("event_code", "event_title")
