"""Vistas de autenticación, registro y panel de administración."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from institutional.models import Student
from .decorators import role_required
from .forms import OrganizerCreateForm, StudentRegistrationForm
from .models import Organizer, User, UserRole
from .services import RegistrationError, create_organizer, register_student


def register_view(request):
    """Auto-registro de estudiantes (validado contra la BD institucional)."""
    if request.method == "POST":
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            try:
                register_student(
                    student_id=form.cleaned_data["student_id"],
                    email=form.cleaned_data["email"],
                    username=form.cleaned_data["username"],
                    password=form.cleaned_data["password"],
                )
                messages.success(request, "Cuenta creada exitosamente. Ya puedes iniciar sesión.")
                return redirect("accounts:login")
            except RegistrationError as exc:
                form.add_error(None, str(exc))
    else:
        form = StudentRegistrationForm()
    return render(request, "accounts/register.html", {"form": form})


@login_required
def home_redirect(request):
    """Enruta a cada usuario a su pantalla principal según el rol."""
    user = request.user
    if user.is_admin_role:
        return redirect("accounts:admin_dashboard")
    if user.is_organizer:
        return redirect("events:organizer_dashboard")
    return redirect("events:catalog")


# ---------------------------------------------------------------------------
# Administración (jefe de Bienestar)
# ---------------------------------------------------------------------------
@role_required(UserRole.ADMIN)
def admin_dashboard(request):
    organizers = (
        Organizer.objects.select_related("user").order_by("user__username")
    )
    context = {
        "organizers": organizers,
        "total_students": User.objects.filter(role=UserRole.STUDENT).count(),
        "total_organizers": organizers.count(),
    }
    return render(request, "accounts/admin_dashboard.html", context)


@role_required(UserRole.ADMIN)
def admin_create_organizer(request):
    if request.method == "POST":
        form = OrganizerCreateForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            try:
                create_organizer(
                    employee_id=cd["employee_id"],
                    username=cd["username"],
                    password=cd["password"],
                    organizer_type=cd["organizer_type"],
                    extra=cd,
                )
                messages.success(request, f"Organizador '{cd['username']}' creado correctamente.")
                return redirect("accounts:admin_dashboard")
            except RegistrationError as exc:
                form.add_error(None, str(exc))
    else:
        form = OrganizerCreateForm()
    return render(request, "accounts/organizer_form.html", {"form": form})
