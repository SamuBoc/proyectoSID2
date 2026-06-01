"""
Usuarios y organizadores propios de UniPlan (PostgreSQL, tablas up_*).

User extiende AbstractUser para reutilizar todo el sistema de autenticación,
sesiones y hashing de contraseñas de Django (cero configuración de beans).
Se mapea a la tabla up_users.
"""

from django.contrib.auth.models import AbstractUser
from django.db import models


class UserRole(models.TextChoices):
    STUDENT = "STUDENT", "Estudiante"
    ORGANIZER = "ORGANIZER", "Organizador"
    ADMIN = "ADMIN", "Administrador"


class User(AbstractUser):
    """Usuario de la plataforma UniPlan -> tabla up_users."""

    role = models.CharField(
        max_length=20, choices=UserRole.choices, default=UserRole.STUDENT
    )
    # Vínculo con la BD institucional (uno u otro, no ambos)
    student_institutional_id = models.CharField(
        max_length=15, null=True, blank=True, unique=True
    )
    employee_institutional_id = models.CharField(
        max_length=15, null=True, blank=True, unique=True
    )

    class Meta:
        db_table = "up_users"

    @property
    def is_student(self):
        return self.role == UserRole.STUDENT

    @property
    def is_organizer(self):
        return self.role == UserRole.ORGANIZER

    @property
    def is_admin_role(self):
        return self.role == UserRole.ADMIN or self.is_superuser


class OrganizerType(models.TextChoices):
    PROFESSOR = "PROFESSOR", "Profesor"
    STUDENT_LEADER = "STUDENT_LEADER", "Líder estudiantil"
    WELFARE_STAFF = "WELFARE_STAFF", "Personal de Bienestar"


class Organizer(models.Model):
    """Datos extendidos del organizador -> tabla up_organizers."""

    user = models.OneToOneField(
        "accounts.User", on_delete=models.CASCADE, related_name="organizer_profile"
    )
    organizer_type = models.CharField(max_length=20, choices=OrganizerType.choices)

    # Profesor
    specialization = models.CharField(max_length=100, null=True, blank=True)
    # Líder estudiantil
    semester = models.IntegerField(null=True, blank=True)
    association_name = models.CharField(max_length=100, null=True, blank=True)
    # Personal de Bienestar
    administrative_area = models.CharField(max_length=100, null=True, blank=True)
    position = models.CharField(max_length=100, null=True, blank=True)

    class Meta:
        db_table = "up_organizers"

    def __str__(self):
        return f"{self.user.username} ({self.get_organizer_type_display()})"
