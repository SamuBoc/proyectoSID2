"""Formularios de autenticación y gestión de organizadores."""

from django import forms

from .models import OrganizerType


class StudentRegistrationForm(forms.Form):
    student_id = forms.CharField(
        label="Código estudiantil", max_length=15,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    email = forms.EmailField(
        label="Correo institucional",
        widget=forms.EmailInput(attrs={"class": "form-control"}),
    )
    username = forms.CharField(
        label="Usuario", min_length=3, max_length=50,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    password = forms.CharField(
        label="Contraseña", min_length=6,
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
    )


class OrganizerCreateForm(forms.Form):
    employee_id = forms.CharField(
        label="Código de empleado", max_length=15,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    username = forms.CharField(
        label="Usuario", min_length=3, max_length=50,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    password = forms.CharField(
        label="Contraseña", min_length=6,
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
    )
    organizer_type = forms.ChoiceField(
        label="Tipo de organizador", choices=OrganizerType.choices,
        widget=forms.Select(attrs={"class": "form-select", "id": "organizer_type"}),
    )
    # Profesor
    specialization = forms.CharField(
        label="Especialización", required=False, max_length=100,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    # Líder estudiantil
    semester = forms.IntegerField(
        label="Semestre", required=False,
        widget=forms.NumberInput(attrs={"class": "form-control"}),
    )
    association_name = forms.CharField(
        label="Asociación", required=False, max_length=100,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    # Personal de Bienestar
    administrative_area = forms.CharField(
        label="Área administrativa", required=False, max_length=100,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    position = forms.CharField(
        label="Cargo", required=False, max_length=100,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
