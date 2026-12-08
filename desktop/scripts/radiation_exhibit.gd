extends Node3D
## Independent qualitative exhibit contrasting electrostatics and ordinary light.
## No calculated fields, charge trajectories, emission or geographic coupling.

const GOLD := Color("#f5cb83")
const BLUE := Color("#79d5fa")
var static_display: Node3D
var light_display: Node3D
var stage: int = 0

func _ready() -> void:
	static_display = Node3D.new()
	add_child(static_display)
	var sphere := SphereMesh.new()
	sphere.radius = 0.32
	sphere.height = 0.64
	static_display.add_child(piece(sphere, BLUE))
	label_at(static_display, "+", Vector3(0, 0, 0.34), Color.WHITE)
	label_at(static_display, "Stationary charge", Vector3(0, 0.75, 0), BLUE)
	label_at(static_display, "Static electric field", Vector3(0, -0.75, 0), Color.WHITE)

	light_display = Node3D.new()
	add_child(light_display)
	var bulb := SphereMesh.new()
	bulb.radius = 0.38
	bulb.height = 0.76
	light_display.add_child(piece(bulb, GOLD))
	var socket := CylinderMesh.new()
	socket.top_radius = 0.19
	socket.bottom_radius = 0.19
	socket.height = 0.34
	var base := piece(socket, Color("#65778e"))
	base.position.y = -0.44
	light_display.add_child(base)
	# Fixed halo artwork, not a propagating field.
	var halo := TorusMesh.new()
	halo.inner_radius = 0.65
	halo.outer_radius = 0.69
	var ring := piece(halo, GOLD.darkened(0.25))
	ring.rotation_degrees.x = 90.0
	light_display.add_child(ring)
	label_at(light_display, "Ordinary light source", Vector3(0, 0.95, 0), GOLD)
	label_at(light_display, "Electromagnetic radiation", Vector3(0, -0.98, 0), Color.WHITE)
	visible = false

func piece(mesh: Mesh, color: Color) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.albedo_color = color
	node.material_override = paint
	return node

func label_at(parent: Node3D, words: String, at: Vector3, color: Color) -> void:
	var label := Label3D.new()
	label.text = words
	label.font_size = 48
	label.pixel_size = 0.003
	label.outline_size = 8
	label.modulate = color
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.position = at
	parent.add_child(label)

func present(chapter_id: String, fraction: float) -> void:
	visible = chapter_id == "radiation_exhibit"
	if not visible:
		return
	stage = 0 if fraction < 0.33 else (1 if fraction < 0.67 else 2)
	static_display.visible = stage == 0
	light_display.visible = stage != 0

func current_note() -> String:
	match stage:
		0: return "A stationary electric charge has an electric field, but does not continuously radiate."
		1: return "Accelerating electric charges can emit electromagnetic radiation. Ordinary visible light is one example of electromagnetic radiation."
		_: return "A static field and radiation are different phenomena. The lamp is an everyday illustration, not an emission model."
