extends Node3D
## Independent classroom exhibit: five named atmospheric regions.
## Equal-sized display blocks are artwork, not atmospheric shell geometry.

const NAMES := ["Troposphere", "Stratosphere", "Mesosphere", "Thermosphere", "Exosphere"]
const NOTES := [
	"Most weather occurs here. Surface observations and technological effects are distinct from the origin of a disturbance.",
	"The ozone layer is located primarily here. Atmospheric layer names describe environmental structure, not electromagnetic effects.",
	"Many meteors become luminous here. Visible light from atmospheric processes should not be confused with invisible ionizing radiation.",
	"Natural auroras illustrate interactions of charged particles with atmospheric matter. They are not measurements of EMP.",
	"The outermost region gradually merges into space. The magnetic environment extends beyond the conventional atmospheric classification."
]
const COLORS := [
	Color("#3c9ac1"), Color("#397ab6"), Color("#5266a7"),
	Color("#7169a9"), Color("#887bb5")
]

var bands: Array[MeshInstance3D] = []
var materials: Array[StandardMaterial3D] = []
var labels: Array[Label3D] = []
var active_band: int = 0

func _ready() -> void:
	var base := MeshInstance3D.new()
	var base_mesh := BoxMesh.new()
	base_mesh.size = Vector3(2.05, 0.16, 0.64)
	base.mesh = base_mesh
	base.position.y = -0.98
	base.material_override = material(Color("#547b67"))
	add_child(base)
	for i in range(NAMES.size()):
		var band := MeshInstance3D.new()
		var box := BoxMesh.new()
		box.size = Vector3(2.0, 0.29, 0.6)
		band.mesh = box
		band.position.y = -0.71 + 0.36 * i
		var paint := material(COLORS[i])
		band.material_override = paint
		bands.append(band)
		materials.append(paint)
		add_child(band)
		var label := Label3D.new()
		label.text = NAMES[i]
		label.font_size = 48
		label.pixel_size = 0.0045
		label.outline_size = 8
		label.position = Vector3(0, band.position.y, 0.32)
		label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		label.no_depth_test = true
		labels.append(label)
		add_child(label)
	visible = false

func material(color: Color) -> StandardMaterial3D:
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.albedo_color = color
	return paint

func present(chapter_id: String, fraction: float) -> void:
	visible = chapter_id == "atmosphere_exhibit"
	if not visible:
		return
	# Fixed narration sections, not a physical process or altitude coordinate.
	active_band = mini(int(clampf(fraction, 0.0, 1.0) * NAMES.size()), NAMES.size() - 1)
	for i in range(bands.size()):
		var selected: bool = i == active_band
		materials[i].albedo_color = COLORS[i].lightened(0.30) if selected else COLORS[i].darkened(0.22)
		labels[i].modulate = Color.WHITE if selected else Color("#c4cbd9")

func current_note() -> String:
	return NAMES[active_band] + " — " + NOTES[active_band]
