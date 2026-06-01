# Verificación de requisitos — UniPlan (Django)

Mapa de cada ítem de la rúbrica / enunciado contra dónde se cumple en el proyecto
Django (`uniplan_dj/`). Estado: ✅ hecho · 🟡 hecho, pendiente de probar con datos reales · ⬜ abierto (lo hace el equipo).

## Entregables de la rúbrica

| # | Requisito | Estado | Dónde |
|---|---|---|---|
| 1 | BD Relacional: DDL + usuario propio + datos + tablas de estadísticas | 🟡 | Institucional: `../university_*.sql`. Propias (`up_*`): migraciones Django (`accounts/`, `events/`). Estadísticas: `events.models.EventStatistics` → `up_event_statistics`. Falta cargarlas en Supabase real. |
| 2 | Modelo de datos MongoDB documentado | ✅ | `MODELO_MONGODB.md` + implementación en `events/mongo.py` |
| 3 | Sustentación MongoDB vs otras NoSQL (10%) | ✅ borrador | Sección final de `MODELO_MONGODB.md` (el equipo la pule para sustentar) |
| 4 | App web funcional con ambas BDs en uso (90%) | 🟡 | PostgreSQL: `accounts`, `institutional`, `EventStatistics`. MongoDB: `events/mongo.py`. Flujo políglota (crear→inscribir→cancelar→informes) **probado con Mongo en memoria** (mongomock): sincroniza Mongo↔PostgreSQL correctamente. Falta probar con Supabase+Atlas reales. |
| 5 | Mínimo 2 informes con valor | ✅ | `events/reports.py` + `/reports/`: (1) Ocupación/cancelaciones por evento [PostgreSQL]; (2) Participación por tipo [MongoDB] |
| 6 | Exportación CSV de inscritos por evento | ✅ | `events/views.py::export_csv` → `/organizer/events/<id>/export-csv/` |
| 7 | Documento de reflexión sobre uso de IAG | ⬜ | Lo redacta el equipo |

## Reglas de negocio del enunciado

| Regla | Estado | Dónde |
|---|---|---|
| Registro estudiante con código + correo, validado contra BD institucional | ✅ | `accounts/services.py::register_student` |
| Organizadores los registra el administrador, validados contra BD institucional | ✅ | `accounts/services.py::create_organizer` + panel admin |
| Organizadores por tipo (Profesor / Líder / Bienestar) con campos propios | ✅ | `accounts.models.Organizer` + `OrganizerCreateForm` |
| No duplicar datos institucionales (solo lectura) | ✅ | `institutional/models.py` todos con `managed=False` |
| Código único de evento al crearlo | ✅ | `events/services.py::generate_event_code` (`EVT-AAAA-NNN`) |
| Estadísticas relacionales consistentes con MongoDB | ✅ | `events/services.py::_update_statistics` (síncrono en inscribir/cancelar) |
| Inscritos visibles solo para organizador/personal autorizado | ✅ | vistas con `@role_required(ORGANIZER, ADMIN)` |

## Validaciones de inscripción por tipo

| Tipo | Estado | Dónde |
|---|---|---|
| Taller → prerequisito académico (BD relacional) | ✅ | `institutional/services.py::has_passed_subject` |
| Torneo → traslape de horario | ✅ | `events/services.py::_validate_by_event_type` |
| Voluntariado → mínimo de horas | 🟡/⬜ | Estructura lista; la lógica de horas depende del modelo que defina el equipo |
| Charla → solo cupo | ✅ | `events/services.py::enroll` |

## Verificación técnica ejecutada

| Comprobación | Resultado |
|---|---|
| `manage.py check` | ✅ 0 issues |
| `manage.py makemigrations --check --dry-run` | ✅ No changes detected |
| `manage.py migrate` (SQLite local) | ✅ aplica; institucionales no se crean (`managed=False`) |
| Auth + render: login, register, panel admin, form organizador | ✅ 200 / redirect correcto |
| Render de todas las plantillas de eventos (datos simulados) | ✅ sin errores de plantilla |
| Flujo crear→inscribir→doble-bloqueo→informes→cancelar (Mongo en memoria + PG) | ✅ sincronización Mongo↔PostgreSQL correcta |
| Flujo en vivo contra MongoDB Atlas real | ⬜ lo prueba el equipo al conectar Atlas |

## Puntos abiertos para el equipo

1. Crear Supabase + Atlas y completar `.env` (ver `README.md`).
2. Cargar los `.sql` institucionales en Supabase y correr `migrate`.
3. Probar el flujo completo con datos reales (registro → crear evento → inscribir → informe → CSV).
4. Definir e implementar la validación de **horas** en voluntariado.
5. Redactar el documento de reflexión sobre IAG.
6. Pulir la sustentación de MongoDB para la presentación.
