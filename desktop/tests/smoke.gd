extends SceneTree
## Run with godot --headless --path desktop --script res://tests/smoke.gd

func _initialize() -> void:
	call_deferred("run")

func require(condition: bool, message: String) -> bool:
	if not condition:
		push_error("FAIL: " + message)
	return condition

func run() -> void:
	var scene := load("res://scenes/main.tscn") as PackedScene
	if scene == null:
		quit(1)
		return
	var app = scene.instantiate()
	root.add_child(app)
	await process_frame
	if not require(app.ready_ok, "startup"):
		quit(1)
		return
	var ok := true
	ok = require(app.playback.chapters.size() == 3, "content loaded") and ok
	ok = require(app.camera.current, "camera active") and ok
	app.camera.zoom(0.01)
	ok = require(is_equal_approx(app.camera.distance, 2.0), "bounded zoom") and ok
	app.camera.reset_view()
	ok = require(is_equal_approx(app.camera.distance, 4.2), "camera reset") and ok
	app.camera.apply_preset("Day side", app.SUN_DIRECTION)
	ok = require(app.camera.position.normalized().dot(app.SUN_DIRECTION.normalized()) > 0.99, "day preset") and ok
	app.camera.apply_preset("Night side", app.SUN_DIRECTION)
	ok = require(app.camera.position.normalized().dot(app.SUN_DIRECTION.normalized()) < -0.99, "night preset") and ok
	app.camera.apply_preset("Terminator", app.SUN_DIRECTION)
	ok = require(absf(app.camera.position.normalized().dot(app.SUN_DIRECTION.normalized())) < 0.001, "terminator preset") and ok
	app.camera.reset_view()
	app.set_clouds(false)
	app.set_stars(false)
	ok = require(not app.clouds_visible and not app.stars_visible, "visual layer toggles") and ok
	app.set_clouds(true)
	app.set_stars(true)
	app.set_quality(2)
	ok = require(app.viewport_container.stretch_shrink == 2, "half resolution") and ok
	app.set_quality(1)
	ok = require(app.viewport_container.stretch_shrink == 1, "full resolution") and ok
	app.select_chapter(1)
	ok = require(app.title_label.text == "From planet to laboratory", "chapter selection") and ok
	app.playback.seek(4.0)
	app.toggle_playback()
	app.playback.tick(7.0)
	app.refresh()
	ok = require(app.playback.index == 2 and is_equal_approx(app.playback.position, 1.0), "next chapter playback") and ok
	app.playback.tick(100.0)
	app.refresh()
	ok = require(not app.playback.playing and is_equal_approx(app.playback.position, 10.0), "stop at end") and ok
	app.select_chapter(0)
	ok = require(app.playback.position == 0.0 and not app.playback.playing, "restart") and ok
	if ok:
		print("PASS: desktop startup, camera limits, content, chapter playback, visual presets and quality")
	quit(0 if ok else 1)
