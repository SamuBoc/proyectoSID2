# UniPlan — Requisitos Funcionales, Rutas y Credenciales

Guía rápida de qué hace la app, en qué URL está cada cosa, qué rol la puede usar y
con qué credenciales entrar a probarla.

> Servidor local: `http://127.0.0.1:8000/`
> El acceso es por rol. Cada usuario aterriza en su pantalla según su rol al entrar a `/`.

---

## Requisitos funcionales (RF) y dónde encontrarlos

| RF | Descripción | Ruta | Método | Rol | Código (vista) |
|----|-------------|------|--------|-----|----------------|
| RF-01 | Registro de estudiante (validado contra BD institucional: código + correo) | `/auth/register/` | GET/POST | Público | `accounts/views.py::register_view` |
| RF-02 | Inicio de sesión | `/auth/login/` | GET/POST | Público | `accounts/urls.py` (LoginView) |
| RF-03 | Cierre de sesión | `/auth/logout/` | POST | Autenticado | LogoutView |
| RF-04 | Catálogo de eventos con filtros (tipo, estado) | `/catalog/` | GET | Autenticado | `events/views.py::catalog` |
| RF-05 | Detalle de un evento (campos específicos por tipo) | `/events/<code>/` | GET | Autenticado | `events/views.py::detail` |
| RF-06 | Inscripción a un evento (con validación por tipo) | `/registrations/enroll/<event_id>/` | POST | Estudiante | `events/views.py::enroll` |
| RF-07 | Cancelación de inscripción (libera cupo) | `/registrations/cancel/<event_id>/` | POST | Estudiante | `events/views.py::cancel` |
| RF-08 | Mis inscripciones | `/me/registrations/` | GET | Estudiante | `events/views.py::my_registrations` |
| RF-09 | Crear evento por tipo (Taller/Charla/Torneo/Voluntariado/Otro) | `/events/create/` | GET/POST | Organizador/Admin | `events/views.py::create_event` |
| RF-10 | Dashboard del organizador (mis eventos) | `/organizer/dashboard/` | GET | Organizador/Admin | `events/views.py::organizer_dashboard` |
| RF-11 | Lista de inscritos de un evento | `/organizer/events/<event_id>/attendees/` | GET | Organizador/Admin | `events/views.py::attendees` |
| RF-12 | Exportar inscritos a CSV | `/organizer/events/<event_id>/export-csv/` | GET | Organizador/Admin | `events/views.py::export_csv` |
| RF-13 | Informes (2): ocupación [PostgreSQL] + participación por tipo [MongoDB] | `/reports/` | GET | Organizador/Admin | `events/views.py::reports_view` |
| RF-14 | Panel de administración (jefe de Bienestar) | `/auth/admin-panel/` | GET | Admin | `accounts/views.py::admin_dashboard` |
| RF-15 | Alta de organizador (validado contra BD institucional) | `/auth/admin-panel/organizers/new/` | GET/POST | Admin | `accounts/views.py::admin_create_organizer` |
| RF-16 | Admin de Django (gestión directa) | `/admin/` | GET | Admin/superuser | Django admin |

### Validaciones de inscripción por tipo (parte de RF-06)
| Tipo de evento | Validación | Código |
|---|---|---|
| Taller | Prerequisito académico (consulta `enrollments` en PostgreSQL) | `events/services.py::_validate_by_event_type` + `institutional/services.py::has_passed_subject` |
| Torneo | Traslape de horario con otro torneo activo | `events/services.py::_has_time_overlap` |
| Voluntariado | Cupo (horas mínimas: punto abierto del equipo) | `events/services.py` |
| Charla / Otro | Solo disponibilidad de cupo | `events/services.py::enroll` |

---

## Credenciales de acceso

### ✅ Cuentas YA creadas en Supabase (listas para entrar)
| Rol | Usuario | Contraseña | Notas |
|---|---|---|---|
| Administrador | `admin` | `admin123` | Jefe de Bienestar; superuser |
| Estudiante | `laura` | `laura123` | Registrado (Laura Hernández, código 2001) |
| Organizador | `prof.juan` | `prof123` | Profesor (empleado 1001, Juan Pérez) |

> Estas tres cuentas ya existen en la BD de Supabase y sirven para entrar de inmediato
> (una vez que MongoDB Atlas esté conectado para ver eventos).

### Crear más administradores
`python manage.py create_admin --username otro --password ***`

### Estudiantes (para probar RF-01 registro y luego login)
Los estudiantes **no vienen con cuenta**: se registran en `/auth/register/` usando un
código + correo que exista en la BD institucional (ya cargada en Supabase). Datos válidos:

| Código (RF-01) | Correo institucional | Nombre |
|---|---|---|
| `2001` | `laura.hernandez@univcali.edu.co` | Laura Hernández |
| `2002` | `pedro.martinez@univcali.edu.co` | Pedro Martínez |
| `2003` | `ana.suarez@univcali.edu.co` | Ana Suárez |
| `2004` | `luis.ramirez@univcali.edu.co` | Luis Ramírez |
| `2005` | `sofia.garcia@univcali.edu.co` | Sofía García |

En el registro eliges tú el **usuario y contraseña** (la contraseña mínimo 6 caracteres).

### Organizadores (para probar RF-09..RF-13)
Los crea el **admin** en RF-15 (`/auth/admin-panel/organizers/new/`) con un código de
empleado válido de la BD institucional. Empleados disponibles:

| Código empleado | Nombre | Tipo sugerido |
|---|---|---|
| `1001` | Juan Pérez | Profesor |
| `1007` | Paula Ramírez | Personal de Bienestar |
| `1003` | Carlos López | Profesor |

Al crearlo, el admin define usuario y contraseña del organizador.

---

## Flujo de prueba sugerido (extremo a extremo)
1. Entra como **admin** (`admin` / `admin123`) → `/auth/admin-panel/`.
2. Crea un **organizador** (RF-15) con empleado `1001`, usuario p.ej. `prof.juan`.
3. Entra como ese organizador → **crea un evento** (RF-09), p.ej. una **Charla** (sin prerequisitos).
4. Cierra sesión y **regístrate como estudiante** (RF-01) con código `2001` + correo de Laura.
5. Entra como ese estudiante → **catálogo** (RF-04) → **detalle** (RF-05) → **inscríbete** (RF-06).
6. Vuelve como organizador → **lista de inscritos** (RF-11) → **exporta CSV** (RF-12) → **informes** (RF-13).

---

## Estado de conexión a datos
- **PostgreSQL (Supabase): ✅ LISTO Y VERIFICADO EN VIVO.** Esquema institucional + datos
  cargados; tablas `up_*` creadas con `migrate`; admin + cuentas demo creadas. Login, panel
  admin, registro de estudiante y alta de organizador verificados conectados a Supabase.
  Host del pooler en `.env` (`aws-1-us-west-2.pooler.supabase.com:5432`).
- **MongoDB (Atlas): ⛔ PENDIENTE.** Falta crear el cluster y poner `MONGODB_URI` en `.env`.
  Sin Mongo, el catálogo y el flujo de eventos (RF-04..RF-13) no cargan. El resto (auth,
  admin, registro, organizadores) ya funciona contra Supabase.
