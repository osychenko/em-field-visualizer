# Earth / Radiation / Fields — Phase 22B

An independent Godot 4.3+ desktop foundation. Use the standard (non-.NET)
Godot editor. Compatibility renderer is selected; no Python, npm, Blender,
network access or external textures are needed to run the procedural fallback.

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

## Optional NASA Earth imagery

From the repository root, with the editor closed:

```bash
python desktop/tools/fetch_earth_textures.py
```

This one-time setup requires internet access and Python 3 (standard library
only); the running desktop app does not. Alternatively download the two
JPEGs manually using the filenames documented in
[assets/earth/README.md](assets/earth/README.md). Open the editor again to
import the images, then F5. The panel identifies the loaded imagery or
procedural fallback. No texture binaries are included in Git.

## Visual controls

Day side, Night side, Terminator and Polar presets select viewpoints
relative to a fixed artistic sun direction. Drag and scroll still orbit
and zoom; Reset camera restores the original view. Clouds, atmospheric
rim and procedural stars are independently toggleable. Clouds are either
a static NASA composite or procedural surface art, not a 3D weather model.
The Full/Half resolution option scales the 3D viewport only; the UI
remains full resolution. The FPS readout is the engine-wide frame rate,
not a GPU benchmark. The lighting is decorative rather than astronomical
or photometric; no date, source position or environmental field is modeled.

## Guided planetary tour

The introductory three Earth chapters have fixed, continuous authored camera
tracks and captions. The chapter timeline and complete-tour timeline are
synchronized with the camera and text; their values represent presentation
seconds only. Playback advances through the chapters. Restart tour goes
back to the first chapter. Dragging, zooming, choosing a camera preset or
resetting the camera disables Follow documentary camera so manual
inspection remains possible. Enable the toggle to return to the authored
view at the current position. The tour includes a detached 3D title illustration for two additional
chapters. Microscopic laboratory scenes are not implemented yet.

The revised atmospheric glow uses additive blending and a soft silhouette
fade rather than a hard translucent boundary. The slider changes artistic
brightness only. No bloom post-processing or atmospheric density model
is required. The exact visual appearance still needs local graphical
verification in the Compatibility renderer.

## Phase 22A — Radiation documentary introduction

Phase 22A introduced five chapters and a 50-second presentation
timeline. After the three introductory Earth chapters, it switches to an
abstract 3D title illustration for an energetic event in space and the
concept of invisible gamma radiation. Earth is hidden during these two
chapters. A fixed geometric emblem changes color and rotates slowly; it
does not represent a source position, physical wavefront, trajectory,
exposure region or field. No flashes, physical scales, radiation parameters
or transport are implemented. The artistic chapters are synchronized
with the same chapter/global timeline and camera controls; seeking back
restores the Earth scene and its previous layer settings.

## Phase 22B revised — Globe to atmospheric cutaway

Select **From globe to atmospheric cutaway**. The chapter now lasts 30
presentation seconds (80 seconds total). It starts with the existing
3D globe, dissolves into a separate curved educational illustration,
straightens its bands, and finally cuts to an isolated animated Compton
sketch. This is a cinematic diagram transition, not the projection of
a selected geographical or physical shell. The diagram is a 2D overlay
at native UI resolution; the globe remains rendered in its SubViewport.

The lower three display bands use relative thicknesses from NASA's
approximate conventional boundaries. Above them the vertical scale is
compressed, and the exosphere is open-ended. The approximate boundary
labels describe normal atmospheric structure only. The ionosphere is
described as an overlapping natural plasma region, not a calibrated
overlay. The final photon/electron sketch has no spatial connection to
the atmospheric diagram, no calibrated trajectories or energies, and
no source-region or EMP prediction. All transitions are derived from
the presentation timeline and are reversible when seeking. No new
dependencies or external assets.

References: NASA's atmospheric layer overview below and OpenStax,
University Physics Volume 3, section 6.3, The Compton Effect:
https://openstax.org/books/university-physics-volume-3/pages/6-3-the-compton-effect

### Scientific context for high-altitude EMP

The cutaway includes a separate explanatory panel about the E1, E2 and E3
mechanisms, the natural ionosphere, and the difference between where a
physical disturbance originates and where its effects are observed.
Layer notes relate ordinary atmospheric phenomena to the documentary.
The conventional layer names and compressed diagram are not used to
identify or rank EMP generation regions, calculate a source distribution,
or infer effects. The panel is visible only during the atmosphere chapter.

References for the broad scientific explanation:

- NASA, Earth's Atmosphere: A Multi-layered Cake:
  https://science.nasa.gov/earth/earth-atmosphere/earths-atmosphere-a-multi-layered-cake/
- NASA, Ionosphere, Thermosphere & Mesosphere:
  https://science.nasa.gov/heliophysics/focus-areas/ionosphere_thermosphere_mesosphere/
- U.S. Department of Energy, Understanding Risks Associated with Electromagnetic Pulses:
  https://www.energy.gov/oe/articles/understanding-risks-associated-electromagnetic-pulses

These sources support the broad environmental and resilience context.
E1/E2/E3 terminology also follows DOE's public EMP resilience overview.

## Test

From the repository root:

```bash
godot --headless --path desktop --editor --import
godot --headless --path desktop --script res://tests/smoke.gd
```

The smoke test first checks that the main script compiles and can be instantiated.
A watchdog exits with status 1 if a runtime failure stalls the test.
It checks startup, chapter content, orbit limits/reset and
playback transitions, view presets, layer state, render scale, global seek,
continuous camera tracks, captions and manual camera override. Headless checks do not establish graphical fidelity
or hardware rendering performance. For visual acceptance, run F5 locally,
drag to orbit, scroll to zoom, reset the camera, toggle the rim, select
chapters, scrub playback, and verify play/pause and end-of-story behavior.

## Scope

Three introductory chapters share a planetary scene; two additional
chapters use a detached artistic title illustration, and one uses a
compressed atmospheric infographic and separate microscopic sketch. The optional
NASA imagery is a historical composite; the fallback is not geographic data.
The atmospheric rim is not to scale. The timeline is authored documentary time. There is no physical
source, field solver, exposure map, interaction calculation or predictive
output. No physical explosion animation or effects calculation is included. Later
educational scenes can be authored separately. The existing Python and
web application files are unchanged.

All procedural assets are local. Optional NASA imagery is downloaded separately;
no third-party models or Blender assets are bundled.
