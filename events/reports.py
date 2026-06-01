"""
Informes con valor para el usuario. Cada informe combina las dos persistencias:
estadísticas agregadas en PostgreSQL + datos de eventos en MongoDB.
"""

from .constants import EventType
from .models import EventStatistics
from . import mongo


def occupancy_report():
    """
    Informe 1 — Ocupación y cancelaciones por evento.
    Fuente: up_event_statistics (PostgreSQL). Ayuda al organizador/Bienestar a ver
    qué eventos llenan cupo y cuáles tienen muchas bajas.
    """
    rows = list(
        EventStatistics.objects.all().order_by("-occupancy_percentage", "-total_enrolled")
    )
    totals = {
        "events": len(rows),
        "capacity": sum(r.max_capacity for r in rows),
        "enrolled": sum(r.total_enrolled for r in rows),
        "cancellations": sum(r.total_cancellations for r in rows),
    }
    return rows, totals


def participation_by_type_report():
    """
    Informe 2 — Participación por tipo de evento.
    Fuente: MongoDB (agregación). Muestra cuántos eventos hay de cada tipo,
    cupos ofrecidos y cupos ocupados, con % de ocupación por tipo.
    """
    pipeline = [
        {
            "$group": {
                "_id": "$type",
                "num_events": {"$sum": 1},
                "capacity": {"$sum": "$max_attendees"},
                "enrolled": {"$sum": "$current_attendees"},
            }
        },
        {"$sort": {"enrolled": -1}},
    ]
    raw = list(mongo.events_col().aggregate(pipeline))
    labels = dict(EventType.choices)
    rows = []
    for item in raw:
        capacity = item.get("capacity", 0) or 0
        enrolled = item.get("enrolled", 0) or 0
        rows.append({
            "type": item["_id"],
            "type_label": labels.get(item["_id"], item["_id"]),
            "num_events": item["num_events"],
            "capacity": capacity,
            "enrolled": enrolled,
            "occupancy": round((enrolled / capacity) * 100, 1) if capacity else 0,
        })
    return rows
