# JARVIS 7.37 API

All endpoints require the existing bearer-token authentication.

## POST `/api/v737/freecad/review`
`{"confirmed":true}` prepares a read-only FreeCAD macro. The macro writes a JSON inspection and exports visible shapes to STL when run manually.

## POST `/api/v737/freecad/constrained-sketch`
`{"kind":"rectangle","dimensions":{"width":30,"height":20},"confirmed":true}` prepares a dimensionally constrained sketch macro. `kind` may be `rectangle` or `circle`.

## POST `/api/v737/julia/prepare-rig`
`{"confirmed":true}` creates a Blender Python generator. It does not claim to have generated a GLB unless the user runs Blender.

## POST `/api/v737/engineering/workflow`
`{"title":"...","goal":"...","cad_path":"...FCStd","arduino_path":"...","confirmed":true}` creates an operational task and read-only firmware preview. Paths must be within `JARVIS_PROJECTS_DIR`.

## POST `/api/v737/engineering/report`
`{"task_id":"...","confirmed":true}` consolidates registered task context and events into Markdown.

## POST `/api/v737/freecad/3d-preview`
`{"object_name":"Box","operation":"box_dimensions","parameters":{"Length":30,"Width":20,"Height":10},"confirmed":true}` prepares a macro that exports baseline and proposed STL files for comparison. The source object is not modified. Cylinder requests require `Radius` and `Height`.
