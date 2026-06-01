"""
Modelos de la BD institucional (PostgreSQL).

SOLO LECTURA: UniPlan consulta estos datos pero NUNCA los modifica.
Todos llevan `managed = False`, así Django nunca intenta crear ni alterar estas
tablas — provienen de los scripts university_schema_postgresql.sql /
university_full_data_postgresql.sql cargados en Supabase.

Nota: el DDL está en MAYÚSCULAS pero PostgreSQL pliega los identificadores sin
comillas a minúsculas; por eso db_table/db_column van en minúscula.
"""

from django.db import models


class Faculty(models.Model):
    code = models.IntegerField(primary_key=True, db_column="code")
    name = models.CharField(max_length=40, db_column="name")
    location = models.CharField(max_length=15, db_column="location")
    phone_number = models.CharField(max_length=15, db_column="phone_number")
    dean_id = models.CharField(max_length=15, null=True, db_column="dean_id")

    class Meta:
        managed = False
        db_table = "faculties"

    def __str__(self):
        return self.name


class Area(models.Model):
    code = models.IntegerField(primary_key=True, db_column="code")
    name = models.CharField(max_length=20, db_column="name")
    faculty_code = models.IntegerField(db_column="faculty_code")
    coordinator_id = models.CharField(max_length=15, db_column="coordinator_id")

    class Meta:
        managed = False
        db_table = "areas"

    def __str__(self):
        return self.name


class Program(models.Model):
    code = models.IntegerField(primary_key=True, db_column="code")
    name = models.CharField(max_length=40, db_column="name")
    area_code = models.IntegerField(db_column="area_code")

    class Meta:
        managed = False
        db_table = "programs"

    def __str__(self):
        return self.name


class Subject(models.Model):
    code = models.CharField(max_length=10, primary_key=True, db_column="code")
    name = models.CharField(max_length=30, db_column="name")
    program_code = models.IntegerField(db_column="program_code")

    class Meta:
        managed = False
        db_table = "subjects"

    def __str__(self):
        return f"{self.code} - {self.name}"


class CourseGroup(models.Model):
    """Tabla GROUPS (renombrada para evitar conflicto con auth Group)."""

    nrc = models.CharField(max_length=10, primary_key=True, db_column="nrc")
    number = models.IntegerField(db_column="number")
    semester = models.CharField(max_length=6, db_column="semester")
    subject_code = models.CharField(max_length=10, db_column="subject_code")
    professor_id = models.CharField(max_length=15, db_column="professor_id")

    class Meta:
        managed = False
        db_table = "groups"

    def __str__(self):
        return f"NRC {self.nrc}"


class Employee(models.Model):
    id = models.CharField(max_length=15, primary_key=True, db_column="id")
    first_name = models.CharField(max_length=30, db_column="first_name")
    last_name = models.CharField(max_length=30, db_column="last_name")
    email = models.CharField(max_length=30, db_column="email")
    contract_type = models.CharField(max_length=30, db_column="contract_type")
    employee_type = models.CharField(max_length=30, db_column="employee_type")
    faculty_code = models.IntegerField(db_column="faculty_code")
    campus_code = models.IntegerField(db_column="campus_code")
    birth_place_code = models.IntegerField(db_column="birth_place_code")

    class Meta:
        managed = False
        db_table = "employees"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def __str__(self):
        return f"{self.full_name} ({self.id})"


class Student(models.Model):
    id = models.CharField(max_length=15, primary_key=True, db_column="id")
    first_name = models.CharField(max_length=30, db_column="first_name")
    last_name = models.CharField(max_length=30, db_column="last_name")
    email = models.CharField(max_length=50, db_column="email")
    birth_date = models.DateField(db_column="birth_date")
    birth_place_code = models.IntegerField(db_column="birth_place_code")
    campus_code = models.IntegerField(db_column="campus_code")

    class Meta:
        managed = False
        db_table = "students"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def __str__(self):
        return f"{self.full_name} ({self.id})"
