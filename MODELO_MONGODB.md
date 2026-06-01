# Modelo de datos MongoDB — UniPlan

MongoDB guarda los datos **operacionales y de esquema flexible**: los eventos
(cuyos campos varían según el tipo) y las inscripciones. Lo relacional y agregado
vive en PostgreSQL.

Base de datos: `uniplan` · Colecciones: `events`, `event_registrations`.

---

## Colección `events`

Un documento por evento. Solo se llena el bloque de detalles correspondiente a su
`type`; los demás quedan en `null`. Eso es exactamente lo que hace cómodo a MongoDB:
distintos tipos de evento conviven en la misma colección sin columnas vacías.

```jsonc
{
  "_id": ObjectId("..."),
  "code": "EVT-2026-001",          // código único legible (generado por la app)
  "title": "Taller de Git",
  "description": "Introducción a control de versiones",
  "type": "WORKSHOP",              // WORKSHOP | TALK | TOURNAMENT | VOLUNTEERING | OTHER
  "status": "UPCOMING",            // UPCOMING | ONGOING | FINISHED | CANCELLED
  "start_datetime": ISODate("2026-07-01T14:00:00Z"),
  "end_datetime":   ISODate("2026-07-01T17:00:00Z"),
  "location": "Lab 401",
  "max_attendees": 30,
  "current_attendees": 12,
  "organizer_username": "prof.perez",
  "created_at": ISODate("2026-06-01T10:00:00Z"),

  // --- Solo uno de estos bloques está poblado según "type" ---
  "workshop_details": {
    "required_materials": ["Laptop", "Git instalado"],
    "prerequisite_subject_code": "MAT101",
    "prerequisite_subject_name": "Cálculo I",
    "minimum_semester": 3
  },
  "talk_details": null,
  "tournament_details": null,
  "volunteering_details": null,
  "other_details": null
}
```

### Bloques de detalle por tipo

| Bloque | Campos |
|---|---|
| `workshop_details` (Taller) | `required_materials[]`, `prerequisite_subject_code`, `prerequisite_subject_name`, `minimum_semester` |
| `talk_details` (Charla) | `speaker_name`, `speaker_profile`, `speaker_affiliation`, `related_links[]`, `extended_description` |
| `tournament_details` (Torneo) | `sport`, `rules`, `number_of_teams`, `players_per_team`, `tournament_structure` |
| `volunteering_details` (Voluntariado) | `cause`, `required_hours`, `activities[]`, `meeting_point`, `responsible` |
| `other_details` (Otro) | `notes` (campo libre) |

**Índices:** `code` (único), `organizer_username`, `type`, `status`.

---

## Colección `event_registrations`

Un documento por inscripción de un estudiante a un evento.

```jsonc
{
  "_id": ObjectId("..."),
  "event_id": "665f...",            // _id del evento (como string)
  "event_code": "EVT-2026-001",     // desnormalizado para listados rápidos
  "event_title": "Taller de Git",   // desnormalizado
  "student_username": "juan.lopez",
  "student_institutional_id": "A00123456",
  "status": "ACTIVE",               // ACTIVE | CANCELLED
  "registration_date": ISODate("2026-06-10T09:30:00Z"),
  "cancellation_date": null
}
```

Se **desnormalizan** `event_code` y `event_title` para evitar joins al listar las
inscripciones de un estudiante o los inscritos de un evento.

**Índices:** `student_username`, `event_id`.

---

## Por qué MongoDB y no otra NoSQL (resumen para sustentación)

- **Documento = evento**: el caso de uso es "un agregado autocontenido con
  estructura variable por tipo". Encaja con un store **documental**, no clave-valor
  (Redis) ni columnar (Cassandra) ni grafos (Neo4j).
- **Esquema flexible real**: cada tipo de evento tiene campos distintos. En una BD
  documental se modela sin tablas dispersas ni `ALTER TABLE`.
- **Consultas ricas**: filtros por tipo/estado/fecha y **agregaciones** (informe de
  participación por tipo) salen directo con el *aggregation framework*.
- **Madurez y ecosistema**: Atlas (free tier), driver oficial `pymongo`, amplia
  documentación — apropiado para un proyecto académico con despliegue gratuito.

> Lo transaccional/consistente fuerte (validación de prerequisitos, estadísticas
> agregadas) se deja en PostgreSQL. Cada motor hace lo que mejor sabe: **persistencia
> políglota**.
