"""
Crea (o actualiza) el usuario administrador de UniPlan (jefe de Bienestar).

Uso:
    python manage.py create_admin --username admin --password admin123
"""

from django.core.management.base import BaseCommand

from accounts.models import User, UserRole


class Command(BaseCommand):
    help = "Crea el usuario administrador de UniPlan."

    def add_arguments(self, parser):
        parser.add_argument("--username", default="admin")
        parser.add_argument("--password", default="admin123")
        parser.add_argument("--email", default="admin@uniplan.local")

    def handle(self, *args, **options):
        username = options["username"]
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                "email": options["email"],
                "role": UserRole.ADMIN,
                "is_staff": True,
                "is_superuser": True,
            },
        )
        user.role = UserRole.ADMIN
        user.is_staff = True
        user.is_superuser = True
        user.set_password(options["password"])
        user.save()

        action = "creado" if created else "actualizado"
        self.stdout.write(self.style.SUCCESS(
            f"Administrador '{username}' {action}. Contraseña establecida."
        ))
