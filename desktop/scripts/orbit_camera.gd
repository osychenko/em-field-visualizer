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

func update_pose() -> void:
	position = distance * Vector3(cos(pitch) * sin(yaw), sin(pitch), cos(pitch) * cos(yaw))
	look_at(Vector3.ZERO, Vector3.UP)
