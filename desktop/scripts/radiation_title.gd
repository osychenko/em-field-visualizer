extends Node3D
## A detached three-dimensional documentary title illustration.
## Not a source geometry, trajectory, propagation model, or measurement.

var core: MeshInstance3D
var rings: Array[MeshInstance3D] = []
var core_material: StandardMaterial3D
var ring_materials: Array[StandardMaterial3D] = []

func _ready() -> void:
	core = MeshInstance3D.new()
	var sphere := SphereMesh.new()
	sphere.radius = 0.26
	sphere.height = 0.52
	core.mesh = sphere
	core_material = make_material(Color("#f7d8a0"))
	core.material_override = core_material
	add_child(core)
	var tilts: Array[Vector3] = [Vector3(0.25, 0.0, 0.35), Vector3(1.05, 0.50, -0.15), Vector3(-0.65, 0.95, 0.20)]
	for i in range(tilts.size()):
		var ring := MeshInstance3D.new()
		var mesh := TorusMesh.new()
		mesh.inner_radius = 0.80 + 0.12 * i
		mesh.outer_radius = 0.83 + 0.12 * i
		mesh.rings = 64
		mesh.ring_segments = 24
		ring.mesh = mesh
		ring.rotation = tilts[i]
		var material := make_material(Color("#80cbe9"))
		ring.material_override = material
		rings.append(ring)
		ring_materials.append(material)
		add_child(ring)
	visible = false

func make_material(color: Color) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_color = color
	return material

func present(chapter_id: String, fraction: float) -> void:
	visible = chapter_id == "event_context" or chapter_id == "radiation_concept"
	if not visible:
		return
	var t: float = clampf(fraction, 0.0, 1.0)
	var eased: float = t * t * (3.0 - 2.0 * t)
	# Slow title-card color changes, no flashes, expanding wavefronts or spatial coupling.
	var reveal: float = 0.35 + 0.65 * eased
	core_material.albedo_color = Color("#405d76").lerp(Color("#ffe0a6"), reveal)
	for i in range(rings.size()):
		rings[i].visible = chapter_id == "radiation_concept"
		ring_materials[i].albedo_color = Color("#315269").lerp(Color("#9edcf4"), reveal)
	rotation.y = 0.55 * eased
