"""
Registro de estudiantes y alta de organizadores, validando contra la BD
institucional (PostgreSQL, solo lectura).
"""

from institutional.models import Employee, Student
from .models import Organizer, User, UserRole


class RegistrationError(Exception):
    """Error de registro mostrable al usuario."""


def register_student(student_id, email, username, password):
    # 1. El estudiante debe existir en la BD institucional
    student = Student.objects.filter(pk=student_id).first()
    if student is None:
        raise RegistrationError(
            "Código estudiantil no encontrado en el sistema institucional."
        )

    # 2. El correo debe coincidir con el registro institucional
    if student.email.lower() != email.lower():
        raise RegistrationError("El correo no coincide con el registro institucional.")

    # 3. No debe estar ya registrado en UniPlan
    if User.objects.filter(student_institutional_id=student_id).exists():
        raise RegistrationError("Este estudiante ya tiene una cuenta en UniPlan.")
    if User.objects.filter(username=username).exists():
        raise RegistrationError("El nombre de usuario ya está en uso.")

    # 4. Crear usuario (Django hashea la contraseña)
    user = User(
        username=username,
        email=email,
        role=UserRole.STUDENT,
        student_institutional_id=student_id,
        first_name=student.first_name,
        last_name=student.last_name,
    )
    user.set_password(password)
    user.save()
    return user


def create_organizer(employee_id, username, password, organizer_type, extra):
    """
    El administrador (Bienestar) da de alta organizadores. Se valida que el
    empleado exista en la BD institucional. `extra` trae los campos específicos
    por tipo (specialization / semester / association_name / ...).
    """
    employee = Employee.objects.filter(pk=employee_id).first()
    if employee is None:
        raise RegistrationError(
            "Código de empleado no encontrado en el sistema institucional."
        )
    if User.objects.filter(employee_institutional_id=employee_id).exists():
        raise RegistrationError("Este empleado ya tiene una cuenta de organizador.")
    if User.objects.filter(username=username).exists():
        raise RegistrationError("El nombre de usuario ya está en uso.")

    user = User(
        username=username,
        email=employee.email,
        role=UserRole.ORGANIZER,
        employee_institutional_id=employee_id,
        first_name=employee.first_name,
        last_name=employee.last_name,
    )
    user.set_password(password)
    user.save()

    Organizer.objects.create(
        user=user,
        organizer_type=organizer_type,
        specialization=extra.get("specialization"),
        semester=extra.get("semester"),
        association_name=extra.get("association_name"),
        administrative_area=extra.get("administrative_area"),
        position=extra.get("position"),
    )
    return user
