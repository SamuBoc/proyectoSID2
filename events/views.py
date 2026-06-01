"""Vistas de catálogo, detalle, creación, inscripción, organizador e informes."""

import csv

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import role_required
from accounts.models import UserRole
from . import mongo, reports, services
from .constants import EventStatus, EventType
from .forms import EventCreateForm


# ---------------------------------------------------------------------------
# Catálogo y detalle (cualquier usuario autenticado)
# ---------------------------------------------------------------------------
@login_required
def catalog(request):
    event_type = request.GET.get("type") or None
    status = request.GET.get("status") or None
    context = {
        "events": mongo.filter_events(event_type, status),
        "types": EventType.choices,
        "statuses": EventStatus.choices,
        "selected_type": event_type,
        "selected_status": status,
    }
    return render(request, "events/catalog.html", context)


@login_required
def detail(request, code):
    event = mongo.find_event_by_code(code)
    if event is None:
        messages.error(request, f"Evento no encontrado: {code}")
        return redirect("events:catalog")

    already_enrolled = mongo.exists_active_registration(event["id"], request.user.username)
    return render(request, "events/detail.html", {
        "event": event,
        "already_enrolled": already_enrolled,
    })


# ---------------------------------------------------------------------------
# Creación de eventos (organizador / admin)
# ---------------------------------------------------------------------------
@role_required(UserRole.ORGANIZER, UserRole.ADMIN)
def create_event(request):
    if request.method == "POST":
        form = EventCreateForm(request.POST)
        if form.is_valid():
            try:
                event = services.create_event(form.build_event_data(), request.user.username)
                messages.success(request, f"Evento creado: {event['code']}")
                return redirect("events:organizer_dashboard")
            except services.BusinessError as exc:
                form.add_error(None, str(exc))
    else:
        form = EventCreateForm()
    return render(request, "events/create.html", {"form": form})


# ---------------------------------------------------------------------------
# Inscripción / cancelación (estudiante)
# ---------------------------------------------------------------------------
@require_POST
@role_required(UserRole.STUDENT)
def enroll(request, event_id):
    try:
        services.enroll(event_id, request.user)
        messages.success(request, "Te inscribiste exitosamente.")
    except services.BusinessError as exc:
        messages.error(request, str(exc))
    return redirect("events:catalog")


@require_POST
@role_required(UserRole.STUDENT)
def cancel(request, event_id):
    try:
        services.cancel(event_id, request.user)
        messages.success(request, "Inscripción cancelada. El cupo fue liberado.")
    except services.BusinessError as exc:
        messages.error(request, str(exc))
    return redirect("events:my_registrations")


@role_required(UserRole.STUDENT)
def my_registrations(request):
    regs = mongo.find_registrations_by_student(request.user.username)
    return render(request, "events/my_registrations.html", {"registrations": regs})


# ---------------------------------------------------------------------------
# Organizador
# ---------------------------------------------------------------------------
@role_required(UserRole.ORGANIZER, UserRole.ADMIN)
def organizer_dashboard(request):
    events = mongo.find_by_organizer(request.user.username)
    return render(request, "events/organizer_dashboard.html", {"events": events})


@role_required(UserRole.ORGANIZER, UserRole.ADMIN)
def attendees(request, event_id):
    event = mongo.find_event_by_id(event_id)
    attendee_list = mongo.find_active_attendees(event_id)
    return render(request, "events/attendees.html", {
        "event": event,
        "event_id": event_id,
        "attendees": attendee_list,
    })


@role_required(UserRole.ORGANIZER, UserRole.ADMIN)
def export_csv(request, event_id):
    attendee_list = mongo.find_active_attendees(event_id)
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="inscritos-{event_id}.csv"'
    writer = csv.writer(response)
    writer.writerow(["Usuario", "ID Institucional", "Fecha Inscripción", "Estado"])
    for reg in attendee_list:
        writer.writerow([
            reg.get("student_username", ""),
            reg.get("student_institutional_id", ""),
            reg.get("registration_date", ""),
            reg.get("status", ""),
        ])
    return response


# ---------------------------------------------------------------------------
# Informes (organizador / admin)
# ---------------------------------------------------------------------------
@role_required(UserRole.ORGANIZER, UserRole.ADMIN)
def reports_view(request):
    occupancy_rows, occupancy_totals = reports.occupancy_report()
    by_type = reports.participation_by_type_report()
    return render(request, "events/reports.html", {
        "occupancy_rows": occupancy_rows,
        "occupancy_totals": occupancy_totals,
        "by_type": by_type,
    })
