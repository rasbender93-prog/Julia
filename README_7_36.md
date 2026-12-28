# JARVIS 7.36 — Julia Engineering Workflow

## FreeCAD
- Read-only structured inspection macro exports active/open documents, objects, TypeIds, properties, group hierarchy, dependencies and expression-engine metadata to JSON.
- Parametric change workflow creates two separate macros: a read-only before/proposed preview export, and an apply macro. The apply macro recomputes in memory but does not save.
- Sketch generator creates a rectangle or circle Sketcher document. Execution is manual and saving remains manual.

## Arduino IDE
- Opens a selected sketch in Arduino IDE on Windows when `JARVIS_ARDUINO_IDE_EXE` is configured.
- Read-only source preview for `.ino`, `.h`, `.hpp`, `.cpp`, `.c`.
- Library review extracts include directives and compares headers heuristically with `arduino-cli lib list`.
- Compilation diagnostics parse compiler output. Compile only; no upload, flash, board access, or library installation.

## Julia GLB
- Bundled `julia_starter_v736.glb` is a modular low-poly starter asset.
- Three.js GLTFLoader loads it and animates named mesh nodes for head/arm motion, gaze, blinking, expressions and approximate Portuguese vowel/consonant visemes.
- This starter GLB uses separate rigid mesh parts and a runtime node hierarchy; it is not yet a production skinned mesh with deformable weights or a complete facial morph-target rig.
- The loader falls back to the previous vector avatar if WebGL/CDN loading fails.

## Operational memory
- SQLite tables store user-created tasks, status, app handoffs, checkpoints, summaries, artifact paths and metadata.
- The browser keeps the selected task ID locally; the authoritative task/event record remains in the JARVIS database.
- Memory is explicit and task-scoped; no passive capture of screen, files, browser content or IDE buffers.

## Configuration
- `JARVIS_PROJECTS_DIR` defines the allowed project root.
- `JARVIS_FREECAD_EXE` and `JARVIS_ARDUINO_IDE_EXE` configure Windows executables.
- `arduino-cli` must be installed separately and available on PATH.
- Three.js/GLTFLoader are loaded from jsDelivr; internet required for the 3D view.

## Safety / supervision
- No arbitrary Python macro or shell command is accepted.
- CAD changes are allowlisted and split into preview and apply macros; saving is always manual.
- Arduino workflow is compile-only. No board upload or hardware activation.
- Library matching is heuristic and never installs libraries.
- Operational memory records only explicit user-approved notes and actions.
