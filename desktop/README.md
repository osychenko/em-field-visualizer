# Earth / Radiation / Fields — Phase 21A

An independent Godot 4.3+ desktop foundation. Use the standard (non-.NET)
Godot editor. Compatibility renderer is selected; no Python, npm, Blender,
network access or external textures are needed to run it.

## Launch locally

Download Godot from https://godotengine.org/download/ and extract the
standard executable. In Project Manager choose Import and select
`desktop/project.godot`, then open the project and press F6 **only if**
the main scene is open, or F5 to run the project normally.

From a terminal, with the Godot executable available on PATH:

```bash
godot --path desktop --editor
godot --path desktop
```

On Windows PowerShell, if Godot is not on PATH, use the actual executable
path, for example:

```powershell
& "C:\Tools\Godot\Godot.exe" --path desktop --editor
```

The example path is not a required installation location. Run on a local
graphical desktop; the remote Ubuntu VM can be used for headless checks.

## Test

From the repository root:

```bash
godot --headless --path desktop --editor --import
godot --headless --path desktop --script res://tests/smoke.gd
```

The smoke test checks startup, chapter content, orbit limits/reset and
playback transitions. Headless checks do not establish graphical fidelity
or hardware rendering performance. For visual acceptance, run F5 locally,
drag to orbit, scroll to zoom, reset the camera, toggle the rim, select
chapters, scrub playback, and verify play/pause and end-of-story behavior.

## Scope

Three introductory chapters share a stylized planetary scene. The
procedural surface is not geographic data; the atmospheric rim is not to
scale. The timeline is authored documentary time. There is no physical
source, field solver, exposure map, interaction calculation or predictive
output. No explosion animation is included in this foundation. Later
educational scenes can be authored separately. The existing Python and
web application files are unchanged.

All code and placeholder assets are procedural and local. No NASA imagery,
third-party models or Blender assets have been bundled yet.
