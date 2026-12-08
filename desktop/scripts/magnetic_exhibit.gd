extends Node3D
## Independent qualitative classroom exhibit, using a compass and static
## symbols. No particle propagation, field solver or cross-scene state.

const CYAN := Color("#79d5fa")
const GOLD := Color("#f5cb83")
const RED := Color("#ef8585")
const MUTED := Color("#536d89")
var compass: Node3D
var parallel_card: Node3D
var transverse_card: Node3D
var stage: int = 0

func _ready() -> void:
	compass = Node3D.new()
	add_child(compass)
	var dial := CylinderMesh.new()
	dial.top_radius = 0.73
	dial.bottom_radius = 0.73
	dial.height = 0.10
	var face := mesh_piece(dial, MUTED)
	face.rotation_degrees.x = 90.0
	compass.add_child(face)
	var needle := Node3D.new()
	compass.add_child(needle)
	var north := BoxMesh.new()
	north.size = Vector3(0.13, 0.53, 0.08)
	var red := mesh_piece(north, RED)
	red.position = Vector3(0, 0.265, 0.10)
	needle.add_child(red)
	var white := mesh_piece(north, Color("#e0eefc"))
	white.position = Vector3(0, -0.265, 0.10)
	needle.add_child(white)
	needle.rotation_degrees.z = -25.0
	label_at(compass, "N", Vector3(0.34, 0.72, 0.12), RED)
	label_at(compass, "Compass: local field direction", Vector3(0, -1.02, 0), CYAN)
	parallel_card = make_card("Motion along field", "No magnetic deflection", false)
	add_child(parallel_card)
	transverse_card = make_card("Motion across field", "Magnetic force changes direction", true)
	add_child(transverse_card)
	visible = false

func mesh_piece(mesh: Mesh, color: Color) -> MeshInstance3D:
	var piece := MeshInstance3D.new()
	piece.mesh = mesh
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.albedo_color = color
	piece.material_override = paint
	return piece

func label_at(parent: Node3D, words: String, at: Vector3, color: Color) -> void:
	var label := Label3D.new()
	label.text = words
	label.font_size = 48
	label.pixel_size = 0.0030
	label.outline_size = 8
	label.modulate = color
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.position = at
	parent.add_child(label)

func make_card(title: String, conclusion: String, transverse: bool) -> Node3D:
	var card := Node3D.new()
	var background := BoxMesh.new()
	background.size = Vector3(2.18, 1.65, 0.04)
	card.add_child(mesh_piece(background, Color("#14283d")))
	label_at(card, title, Vector3(0, 0.62, 0.08), Color.WHITE)
	label_at(card, "B  ↑   ↑   ↑", Vector3(0, 0.26, 0.08), CYAN)
	label_at(card, "q   →" if transverse else "q   ↑", Vector3(0, -0.14, 0.08), GOLD)
	label_at(card, conclusion, Vector3(0, -0.62, 0.08), Color("#e0eefc"))
	return card

func present(chapter_id: String, fraction: float) -> void:
	visible = chapter_id == "magnetic_exhibit"
	if not visible:
		return
	stage = 0 if fraction < 1.0/3.0 else (1 if fraction < 2.0/3.0 else 2)
	compass.visible = stage == 0
	parallel_card.visible = stage == 1
	transverse_card.visible = stage == 2

func current_note() -> String:
	match stage:
		0: return "A compass indicates the direction of the local magnetic field."
		1: return "For motion parallel to a magnetic field, the magnetic force is zero."
		_: return "A magnetic force can change a moving charge's direction without doing work. The card is qualitative, not a trajectory or a field calculation."
