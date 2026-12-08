extends SceneTree
## Run with godot --headless --path desktop --script res://tests/smoke.gd

func _initialize() -> void:
	call_deferred("run")

func require(condition: bool, message: String) -> bool:
	if not condition:
		push_error("FAIL: " + message)
	return condition

func run() -> void:
	# A broken scene script must not leave the headless process running.
	var watchdog := create_timer(15.0)
	watchdog.timeout.connect(func():
		push_error("FAIL: smoke test timed out")
		quit(1)
	)
	var main_script := load("res://scripts/main.gd") as GDScript
	if not require(main_script != null and main_script.can_instantiate(), "main script compiles"):
		quit(1)
		return
	var scene := load("res://scenes/main.tscn") as PackedScene
	if scene == null:
		quit(1)
		return
	var app = scene.instantiate()
	if not require(app != null and app.get_script() == main_script, "scene has valid main script"):
		if app != null:
			app.free()
		quit(1)
		return
	root.add_child(app)
	await process_frame
	if not require(app.get("ready_ok") == true, "startup"):
		quit(1)
		return
	var ok := true
	ok = require(app.playback.chapters.size() == 6, "content loaded") and ok
	ok = require(app.camera.current, "camera active") and ok
	app.set_cinematic(false)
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
	ok = require(not app.playback.playing and is_equal_approx(app.playback.position, 15.0) and app.playback.index == 5, "stop at end") and ok
	app.select_chapter(0)
	ok = require(app.playback.position == 0.0 and not app.playback.playing, "restart") and ok
	ok = require(is_equal_approx(app.playback.total_duration(), 83.0), "total tour duration") and ok
	app.set_cinematic(true)
	app.playback.seek_story(12.0)
	app.refresh()
	ok = require(app.playback.index == 1 and is_equal_approx(app.playback.position, 0.0), "global seek boundary") and ok
	var left: Vector3 = app.director.pose(0, 1.0)
	var right: Vector3 = app.director.pose(1, 0.0)
	ok = require(left.is_equal_approx(right), "continuous authored camera") and ok
	app.playback.seek_story(17.0)
	app.refresh()
	ok = require(is_equal_approx(app.camera.distance, 3.25), "authored camera interpolation") and ok
	ok = require(app.caption_label.text == "A closer view is not a microscopic simulation", "synchronized caption") and ok
	app.set_cinematic(false)
	var manual_distance: float = app.camera.distance
	app.playback.seek_story(30.0)
	app.refresh()
	ok = require(is_equal_approx(app.camera.distance, manual_distance), "manual camera override") and ok
	app.set_cinematic(true)
	ok = require(not is_equal_approx(app.camera.distance, manual_distance), "resume documentary camera") and ok
	app.playback.seek_story(100.0)
	app.refresh()
	ok = require(is_equal_approx(app.playback.elapsed(), 83.0) and not app.playback.playing, "global end clamp") and ok
	app.select_chapter(3)
	ok = require(app.atmosphere_exhibit.active and app.earth_group.visible and not app.atmosphere_exhibit.visible, "planetary opening") and ok
	ok = require(app.exhibit_note.visible and app.emp_context.visible, "scientific context visible") and ok
	app.playback.seek(6.0)
	app.refresh()
	ok = require(app.atmosphere_exhibit.stage == 1 and app.earth_group.visible, "globe dissolve") and ok
	app.playback.seek(18.0)
	app.refresh()
	ok = require(app.atmosphere_exhibit.stage == 2 and not app.earth_group.visible, "flat diagram") and ok
	app.select_chapter(4)
	ok = require(app.compton_lab.visible and not app.earth_group.visible and not app.atmosphere_exhibit.visible, "independent laboratory") and ok
	ok = require(app.compton_lab.initial_electron.visible and not app.compton_lab.scattered.visible, "initial illustration") and ok
	app.playback.seek(6.0)
	app.refresh()
	ok = require(app.compton_lab.scattered.visible and app.compton_lab.recoil.visible and not app.compton_lab.initial_electron.visible, "outgoing symbols") and ok
	app.playback.seek(0.0)
	app.refresh()
	ok = require(not app.compton_lab.recoil.visible, "reversible laboratory") and ok
	app.select_chapter(5)
	ok = require(app.magnetic_exhibit.visible, "magnetic exhibit visible") and ok
	ok = require(not app.earth_group.visible, "Earth hidden in magnetic exhibit") and ok
	ok = require(not app.compton_lab.visible, "Compton lab hidden in magnetic exhibit") and ok
	ok = require(not app.atmosphere_exhibit.visible and not app.atmosphere_exhibit.active, "atmospheric exhibit inactive in magnetic exhibit") and ok
	ok = require(app.magnetic_exhibit.compass.visible and not app.magnetic_exhibit.parallel_card.visible and not app.magnetic_exhibit.transverse_card.visible, "compass opening") and ok
	app.playback.seek(6.0)
	app.refresh()
	ok = require(app.magnetic_exhibit.stage == 1 and app.magnetic_exhibit.parallel_card.visible and not app.magnetic_exhibit.compass.visible, "parallel motion card") and ok
	app.playback.seek(12.0)
	app.refresh()
	ok = require(app.magnetic_exhibit.stage == 2 and app.magnetic_exhibit.transverse_card.visible and not app.magnetic_exhibit.parallel_card.visible, "transverse motion card") and ok
	app.playback.seek(0.0)
	app.refresh()
	ok = require(app.magnetic_exhibit.stage == 0 and not app.magnetic_exhibit.transverse_card.visible, "reverse seek") and ok
	app.playback.seek_story(5.0)
	app.refresh()
	ok = require(app.earth_group.visible and not app.compton_lab.visible and not app.atmosphere_exhibit.visible and not app.exhibit_note.visible and not app.emp_context.visible, "return to Earth") and ok
	ok = require(not app.magnetic_exhibit.visible, "magnetic exhibit hidden on return to Earth") and ok
	if ok:
		print("PASS: desktop startup, camera limits, content, chapter playback, visual presets, quality, documentary camera, atmosphere, independent laboratory and magnetic exhibit")
	quit(0 if ok else 1)
