extends Camera3D
## Orbit controller for the stylized Earth only.
const HOME_YAW := 0.40
const HOME_PITCH := 0.20
const HOME_DISTANCE := 4.2
var yaw: float = HOME_YAW
var pitch: float = HOME_PITCH
var distance: float = HOME_DISTANCE

func _ready() -> void:
	update_pose()

func orbit(relative: Vector2) -> void:
	yaw -= relative.x * 0.008
	pitch = clampf(pitch + relative.y * 0.008, -1.35, 1.35)
	update_pose()

func zoom(factor: float) -> void:
	distance = clampf(distance * factor, 2.0, 9.0)
	update_pose()

func reset_view() -> void:
	yaw = HOME_YAW
	pitch = HOME_PITCH
	distance = HOME_DISTANCE
	update_pose()

func apply_preset(preset: String, light: Vector3) -> void:
	var direction := light.normalized()
	match preset:
		"Day side":
			pass
		"Night side":
			direction = -direction
		"Terminator":
			direction = Vector3(direction.z, 0.0, -direction.x).normalized()
		"Polar":
			direction = Vector3(0.10, 0.96, 0.25).normalized()
		_:
			reset_view()
			return
	yaw = atan2(direction.x, direction.z)
	pitch = clampf(asin(direction.y), -1.35, 1.35)
	distance = HOME_DISTANCE
	update_pose()

func set_authored_pose(pose: Vector3) -> void:
	# Presentation-only yaw, pitch and dimensionless camera distance.
	yaw = pose.x
	pitch = clampf(pose.y, -1.35, 1.35)
	distance = clampf(pose.z, 2.0, 9.0)
	update_pose()

func update_pose() -> void:
	position = distance * Vector3(cos(pitch) * sin(yaw), sin(pitch), cos(pitch) * cos(yaw))
	look_at(Vector3.ZERO, Vector3.UP)
