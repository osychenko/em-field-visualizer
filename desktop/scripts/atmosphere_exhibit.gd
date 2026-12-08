extends Control
## Authored atmospheric infographic and separate textbook vignette.
## Fixed display coordinates only; not a physical atmosphere or transport model.

const NAMES := ["Troposphere", "Stratosphere", "Mesosphere", "Thermosphere", "Exosphere"]
const COLORS := [Color("#3c9ac1"), Color("#397ab6"), Color("#5266a7"), Color("#7169a9"), Color("#887bb5")]
# Compressed diagram coordinates, bottom to top. Lower three bands
# preserve relative thickness; the upper atmosphere has a separate scale.
const EDGES := [366.0, 346.0, 283.0, 233.0, 65.0, 30.0]
const BOUNDARY_LABELS := ["Surface", "~12 km", "~50 km", "~80 km", "~700 km"]
const BG := Color("#0a1424")
const INK := Color("#e0eefc")
const MUTED := Color("#a0b7ce")
const PHOTON := Color("#f5cb83")
const ELECTRON := Color("#79d5fa")

var phase: float = 0.0
var unfold: float = 0.0
var stage: int = 0
var active: bool = false

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false

func present(chapter_id: String, fraction: float) -> void:
	active = chapter_id == "atmosphere_exhibit"
	phase = clampf(fraction, 0.0, 1.0)
	stage = 0
	unfold = smoothstep(0.16, 0.42, phase)
	if phase >= 0.8:
		stage = 3
	elif phase >= 0.42:
		stage = 2
	elif phase >= 0.16:
		stage = 1
	visible = active and stage != 0
	modulate.a = smoothstep(0.16, 0.31, phase) if stage == 1 else 1.0
	queue_redraw()

func needs_globe() -> bool:
	return active and phase < 0.31

func current_note() -> String:
	match stage:
		0:
			return "Planetary view — the atmosphere surrounds Earth."
		1:
			return "Presentation transition — a curved diagram straightens into a readable cutaway."
		2:
			return "Atmospheric structure — compressed scale; the ionosphere overlaps conventional regions. No layer is identified as an EMP source zone."
		_:
			return "Microscopic vignette — a photon transfers energy and momentum to an electron. This isolated interaction has no altitude or geographic location."

func _draw() -> void:
	if not active or size.x <= 0.0 or size.y <= 0.0:
		return
	draw_rect(Rect2(Vector2.ZERO, size), BG)
	var zoom: float = minf(size.x / 640.0, size.y / 420.0)
	var offset: Vector2 = (size - Vector2(640, 420) * zoom) * 0.5
	draw_set_transform(offset, 0.0, Vector2(zoom, zoom))
	if stage == 3:
		draw_scattering()
	else:
		draw_atmosphere()

func write_at(at: Vector2, value: String, font_size: int = 16, color: Color = INK) -> void:
	draw_string(ThemeDB.fallback_font, at, value, HORIZONTAL_ALIGNMENT_LEFT, -1.0, font_size, color)

func point_on_edge(x: float, y: float) -> Vector2:
	# Presentation-only curvature, not Earth geometry.
	var centered: float = (x - 250.0) / 180.0
	return Vector2(x, y + 34.0 * centered * centered * (1.0 - unfold))

func band_polygon(bottom: float, top: float) -> PackedVector2Array:
	var points := PackedVector2Array()
	for i in range(33):
		var x: float = lerpf(70.0, 430.0, float(i) / 32.0)
		points.append(point_on_edge(x, top))
	for i in range(32, -1, -1):
		var x: float = lerpf(70.0, 430.0, float(i) / 32.0)
		points.append(point_on_edge(x, bottom))
	return points

func draw_atmosphere() -> void:
	for i in range(NAMES.size()):
		var bottom: float = EDGES[i]
		var top: float = EDGES[i+1]
		draw_colored_polygon(band_polygon(bottom, top), COLORS[i].darkened(0.22))
		var y: float = (top + bottom) * 0.5 + 6.0
		if i == 0:
			write_at(Vector2(443, y), NAMES[i], 14)
		else:
			write_at(Vector2(443, y), NAMES[i], 16)
	# Faint surface line follows the authored curvature.
	var ground := PackedVector2Array()
	for i in range(33):
		ground.append(point_on_edge(lerpf(70.0, 430.0, float(i) / 32.0), EDGES[0]))
	draw_polyline(ground, Color("#93c5a5"), 3.0, true)
	if unfold > 0.9:
		for i in range(BOUNDARY_LABELS.size()):
			var y: float = EDGES[i]
			draw_line(Vector2(62,y), Vector2(430,y), Color("#b3d2e7").darkened(0.35), 1.0, true)
			write_at(Vector2(5,y+4), BOUNDARY_LABELS[i], 12, MUTED)
		write_at(Vector2(83, 91), "Upper scale compressed", 14)
		write_at(Vector2(83, 122), "Ionosphere overlaps atmospheric regions", 14)
		write_at(Vector2(83, 142), "Natural plasma / not a source-region map", 12, INK)
		write_at(Vector2(74, 26), "Exosphere continues outward", 13, MUTED)
	write_at(Vector2(20, 397), "Atmospheric structure only  /  broken vertical scale  /  NASA", 15, MUTED)

func arrow(a: Vector2, b: Vector2, color: Color) -> void:
	draw_line(a, b, color, 3.0, true)
	var direction: Vector2 = (b-a).normalized()
	var side: Vector2 = direction.orthogonal()
	draw_colored_polygon(PackedVector2Array([b, b-direction*13.0+side*6.0, b-direction*13.0-side*6.0]), color)

func draw_scattering() -> void:
	# An isolated, authored classroom sketch, not a population or path solver.
	write_at(Vector2(26, 42), "Compton scattering", 30)
	write_at(Vector2(26, 72), "Separate microscopic illustration · no altitude coordinate", 16, MUTED)
	var origin := Vector2(310, 206)
	var incoming := Vector2(62, 206)
	var outgoing := Vector2(524, 128)
	var recoil := Vector2(514, 304)
	var t: float = clampf((phase-0.8)/0.2, 0.0, 1.0)
	arrow(incoming, origin, PHOTON)
	write_at(Vector2(62, 183), "Incoming photon", 18, PHOTON)
	if t < 0.4:
		draw_circle(origin, 10.0, ELECTRON)
		draw_circle(incoming.lerp(origin, t/0.4), 6.0, PHOTON)
		write_at(Vector2(278, 242), "Electron", 16, ELECTRON)
	else:
		arrow(origin, outgoing, PHOTON)
		arrow(origin, recoil, ELECTRON)
		var progress: float = (t-0.4)/0.6
		draw_circle(origin.lerp(outgoing, progress), 6.0, PHOTON)
		draw_circle(origin.lerp(recoil, progress), 10.0, ELECTRON)
		write_at(Vector2(369, 110), "Scattered photon", 18, PHOTON)
		write_at(Vector2(367, 330), "Recoil electron", 18, ELECTRON)
	write_at(Vector2(26, 385), "Energy and momentum are transferred; arrows are illustrative.", 16, MUTED)
	write_at(Vector2(26, 406), "No interaction rate, energy scale or EMP field is calculated.", 14, MUTED)
