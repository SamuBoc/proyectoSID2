from django.urls import path

from . import views

app_name = "events"

urlpatterns = [
    path("catalog/", views.catalog, name="catalog"),
    path("events/create/", views.create_event, name="create"),
    path("events/<str:code>/", views.detail, name="detail"),

    path("registrations/enroll/<str:event_id>/", views.enroll, name="enroll"),
    path("registrations/cancel/<str:event_id>/", views.cancel, name="cancel"),
    path("me/registrations/", views.my_registrations, name="my_registrations"),

    path("organizer/dashboard/", views.organizer_dashboard, name="organizer_dashboard"),
    path("organizer/events/<str:event_id>/attendees/", views.attendees, name="attendees"),
    path("organizer/events/<str:event_id>/export-csv/", views.export_csv, name="export_csv"),

    path("reports/", views.reports_view, name="reports"),
]
