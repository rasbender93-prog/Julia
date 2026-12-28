# API JARVIS 7.35

All routes require the existing JARVIS bearer token.

- `GET /api/v735/freecad/status`
- `GET /api/v735/freecad/projects`
- `POST /api/v735/freecad/open` — `{ "path": "...", "confirmed": true }`
- `POST /api/v735/freecad/prepare-operation` — `{ "operation": "create_box|create_cylinder", "params": {...}, "confirmed": true }`
- `POST /api/v735/freecad/prepare-inspection` — `{ "confirmed": true }`
- `GET /api/v735/arduino/projects`
- `POST /api/v735/arduino/organization-plan` — `{ "project_path": "..." }`
- `POST /api/v735/arduino/compile` — `{ "project_path": "...", "fqbn": "vendor:architecture:board", "confirmed": true }`

`JARVIS_PROJECTS_DIR` is the allowed root for project files. The Arduino compile route is compile-only. FreeCAD inspection and modeling macros must be reviewed and run manually inside FreeCAD.
