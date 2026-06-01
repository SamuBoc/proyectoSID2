"""
Consultas de solo lectura contra la BD institucional que no encajan limpio en
el ORM (p. ej. ENROLLMENTS no tiene PK declarada en el DDL).
"""

from django.db import connection


def has_passed_subject(student_id, subject_code):
    """
    True si el estudiante aprobó (status='Passed') alguna materia con el código
    dado. Une ENROLLMENTS -> GROUPS por NRC, ya que enrollments referencia NRC
    y la materia vive en groups.subject_code.
    """
    if not student_id or not subject_code:
        return False
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT 1
            FROM enrollments e
            JOIN groups g ON g.nrc = e.nrc
            WHERE e.student_id = %s
              AND g.subject_code = %s
              AND e.status = 'Passed'
            LIMIT 1
            """,
            [student_id, subject_code],
        )
        return cursor.fetchone() is not None


def count_passed_subjects(student_id):
    """Número de materias aprobadas por un estudiante (para informes)."""
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT COUNT(*) FROM enrollments WHERE student_id = %s AND status = 'Passed'",
            [student_id],
        )
        return cursor.fetchone()[0]
