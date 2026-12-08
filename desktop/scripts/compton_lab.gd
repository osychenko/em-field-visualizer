extends Node3D
## Fixed independent textbook exhibit. No source, atmospheric location,
## transport, energy parameters, or cross-scene particle state.

const GOLD := Color("#f5cb83")
const BLUE := Color("#79d5fa")
var incoming: Node3D
var scattered: Node3D
var recoil: Node3D
var initial_electron: MeshInstance3D
var stage: int = 0

func _ready() -> void:
	incoming = make_symbol(Vector3(-1.05, 0, 0), Vector3(-0.15, 0, 0), GOLD, "Incoming photon")
	scattered = make_symbol(Vector3(0.15, 0.06, 0), Vector3(1.0, 0.62, 0), GOLD, "Scattered photon")
	recoil = make_symbol(Vector3(0.15, -0.06, 0), Vector3(0.90, -0.65, 0), BLUE, "Recoil electron")
	initial_electron = MeshInstance3D.new()
	var sphere := SphereMesh.new()
	sphere.radius = 0.10
	sphere.height = 0.20
	initial_electron.mesh = sphere
	initial_electron.material_override = paint(BLUE)
	add_child(initial_electron)
	visible = false

func paint(color: Color) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_color = color
	return material

func make_symbol(a: Vector3, b: Vector3, color: Color, caption: String) -> Node3D:
	var group := Node3D.new()
	add_child(group)
	var direction: Vector3 = (b-a).normalized()
	var shaft := MeshInstance3D.new()
	var cylinder := CylinderMesh.new()
	cylinder.top_radius = 0.018
	cylinder.bottom_radius = 0.018
	cylinder.height = a.distance_to(b) - 0.13
	shaft.mesh = cylinder
	shaft.material_override = paint(color)
	shaft.position = (a+b)*0.5-direction*0.065
	shaft.quaternion = Quaternion(Vector3.UP, direction)
	group.add_child(shaft)
	var head := MeshInstance3D.new()
	var cone := CylinderMesh.new()
	cone.top_radius = 0.0
	cone.bottom_radius = 0.065
	cone.height = 0.13
	head.mesh = cone
	head.material_override = paint(color)
	head.position = b-direction*0.065
	head.quaternion = Quaternion(Vector3.UP, direction)
	group.add_child(head)
	var label := Label3D.new()
	label.text = caption
	label.font_size = 48
	label.pixel_size = 0.0035
	label.outline_size = 8
	label.modulate = color
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.position = (a+b)*0.5 + Vector3(0, 0.20 if caption != "Recoil electron" else -0.20, 0.15)
	group.add_child(label)
	return group

func present(chapter_id: String, fraction: float) -> void:
	visible = chapter_id == "compton_lab"
	if not visible:
		return
	stage = 0 if fraction < 0.4 else (1 if fraction < 0.75 else 2)
	# Reveal fixed symbols in teaching order; no computed particle paths.
	initial_electron.visible = stage == 0
	incoming.visible = true
	scattered.visible = stage >= 1
	recoil.visible = stage >= 1

func current_note() -> String:
	match stage:
		0: return "A photon encounters an electron. This is a textbook illustration, not an atmospheric event."
		1: return "The scattered photon carries less energy; the electron receives energy and momentum."
		_: return "The single interaction is distinct from a collective electromagnetic disturbance."
