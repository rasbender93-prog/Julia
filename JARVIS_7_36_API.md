# JARVIS 7.36 API

All routes require the existing bearer token.

## FreeCAD
- `POST /api/v736/freecad/inspect` — `{ "confirmed": true }`; generates a read-only macro.
- `GET /api/v736/freecad/inspection-report?path=...` — reads the JSON report produced by the macro.
- `POST /api/v736/freecad/parametric-change` — `{ "object_name":"Box", "operation":"box_dimensions", "parameters":{"Length":25,"Width":12}, "confirmed":true }`.
- `POST /api/v736/freecad/sketch` — `{ "kind":"rectangle", "dimensions":{"width":20,"height":10}, "confirmed":true }`.

## Arduino IDE
- `GET /api/v736/arduino/source?path=...`
- `GET /api/v736/arduino/libraries?path=...`
- `POST /api/v736/arduino/open` — `{ "project_path":"...", "confirmed":true }`.
- `POST /api/v736/arduino/compile-diagnostics` — `{ "project_path":"...", "fqbn":"vendor:architecture:board", "confirmed":true }`.

## Operational task memory
- `POST /api/v736/tasks` — `{ "title":"...", "goal":"..." }`.
- `GET /api/v736/tasks/{task_id}`.
- `POST /api/v736/tasks/{task_id}/events` — event type, application, summary, artifact and metadata.
- `PATCH /api/v736/tasks/{task_id}` — status and/or context.

All project paths must remain under `JARVIS_PROJECTS_DIR`.
