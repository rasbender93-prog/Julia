# JARVIS 7.32 — Julia Windows Desktop Agent

- Adds authenticated discovery of visible, titled Windows desktop windows through the local Windows API.
- Adds a Julia panel to refresh and display window titles.
- Adds an explicit-confirmation action to bring a selected visible window to the foreground.
- Audits successful focus actions.
- Does not capture screenshots, inspect window contents, inject keyboard/mouse input, execute shell commands, enumerate process command lines, or modify documents.
- On non-Windows hosts, reports the capability as unavailable without attempting desktop access.
- Preserves the 7.31 adapter catalog and all earlier modules.
