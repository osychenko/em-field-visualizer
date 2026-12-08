extends Node

const Playback = preload("res://scripts/playback.gd")
const OrbitCamera = preload("res://scripts/orbit_camera.gd")
const PlanetShader = preload("res://shaders/planet.gdshader")
const RimShader = preload("res://shaders/atmosphere.gdshader")
const StarShader = preload("res://shaders/stars.gdshader")
const Director = preload("res://scripts/documentary_director.gd")
const ComptonLab = preload("res://scripts/compton_lab.gd")
const RadiationExhibit = preload("res://scripts/radiation_exhibit.gd")
const AtmosphereExhibit = preload("res://scripts/atmosphere_exhibit.gd")
const SUN_DIRECTION := Vector3(-0.65, 0.55, 0.8)
const CLEAR_PATH := "res://assets/earth/earth_clear.jpg"
const CLOUD_PATH := "res://assets/earth/earth_cloudy.jpg"

var playback: Playback = Playback.new()
var director: Director = Director.new()
var cinematic: bool = true
var cinematic_toggle: CheckButton
var caption_label: Label
var story_timeline: HSlider
var story_time_label: Label
var rim_material: ShaderMaterial
var earth_group: Node3D
var compton_lab: ComptonLab
var radiation_exhibit: RadiationExhibit
var atmosphere_exhibit: AtmosphereExhibit
var exhibit_note: Label
var emp_context: VBoxContainer
var view_label: Label
var camera: OrbitCamera
var planet: MeshInstance3D
var atmosphere: MeshInstance3D
var viewport_container: SubViewportContainer
var title_label: Label
var kind_label: Label
var body_label: Label
var time_label: Label
var chooser: OptionButton
var timeline: HSlider
var play_button: Button
var last_index: int = -1
var ready_ok: bool = false
var dragging: bool = false
var planet_material: ShaderMaterial
var sky_material: ShaderMaterial
var using_geography: bool = false
var clouds_visible: bool = true
var stars_visible: bool = true
var texture_label: Label
var fps_label: Label
var fps_elapsed: float = 0.0

func _ready() -> void:
	if not playback.load_content() or playback.chapters.size() != Director.TRACKS.size():
		push_error("Cannot load documentary content")
		get_tree().quit(1)
		return
	build_ui()
	build_world()
	refresh()
	ready_ok = true

func build_ui() -> void:
	var root := Control.new()
	add_child(root)
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var bg := ColorRect.new()
	bg.color = Color("#0b1220")
	root.add_child(bg)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var margin := MarginContainer.new()
	root.add_child(margin)
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for side in ["left","right","top","bottom"]:
		margin.add_theme_constant_override("margin_" + side, 18)
	var layout := VBoxContainer.new()
	margin.add_child(layout)
	layout.add_theme_constant_override("separation", 10)
	var heading := Label.new()
	heading.text = "EARTH  /  RADIATION  /  FIELDS"
	heading.add_theme_font_size_override("font_size", 25)
	heading.modulate = Color("#a5d9fa")
	layout.add_child(heading)
	var subtitle := Label.new()
	subtitle.text = "Interactive scientific documentary · Phase 23A.2 · electromagnetic radiation"
	layout.add_child(subtitle)
	var content := HBoxContainer.new()
	content.size_flags_vertical = Control.SIZE_EXPAND_FILL
	content.add_theme_constant_override("separation", 16)
	layout.add_child(content)
	var view_frame := Control.new()
	view_frame.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	view_frame.size_flags_vertical = Control.SIZE_EXPAND_FILL
	view_frame.custom_minimum_size = Vector2(280, 260)
	content.add_child(view_frame)
	viewport_container = SubViewportContainer.new()
	viewport_container.stretch = true
	viewport_container.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	viewport_container.size_flags_vertical = Control.SIZE_EXPAND_FILL
	viewport_container.custom_minimum_size = Vector2(280, 260)
	view_frame.add_child(viewport_container)
	viewport_container.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	atmosphere_exhibit = AtmosphereExhibit.new()
	view_frame.add_child(atmosphere_exhibit)
	atmosphere_exhibit.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	viewport_container.gui_input.connect(on_view_input)
	viewport_container.mouse_exited.connect(func(): dragging = false)
	var sidebar := ScrollContainer.new()
	sidebar.custom_minimum_size.x = 350
	sidebar.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	content.add_child(sidebar)
	var panel := VBoxContainer.new()
	panel.custom_minimum_size.x = 320
	panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	panel.add_theme_constant_override("separation", 9)
	sidebar.add_child(panel)
	kind_label = Label.new()
	kind_label.modulate = Color("#83c9e8")
	panel.add_child(kind_label)
	view_label = Label.new()
	view_label.modulate = Color("#a5d9fa")
	panel.add_child(view_label)
	title_label = Label.new()
	title_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	title_label.add_theme_font_size_override("font_size", 24)
	panel.add_child(title_label)
	body_label = Label.new()
	body_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	body_label.custom_minimum_size.x = 310
	panel.add_child(body_label)
	exhibit_note = Label.new()
	exhibit_note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	exhibit_note.modulate = Color("#a5d9fa")
	exhibit_note.visible = false
	panel.add_child(exhibit_note)
	emp_context = VBoxContainer.new()
	emp_context.visible = false
	panel.add_child(emp_context)
	var context_heading := Label.new()
	context_heading.text = "WHY THIS MATTERS FOR EMP"
	context_heading.modulate = Color("#83c9e8")
	emp_context.add_child(context_heading)
	for explanation in [
		"Atmosphere: radiation interacts with matter and can transfer energy to electrons.",
		"E1: prompt radiation interactions and charged-particle motion.",
		"E2: secondary radiation processes.",
		"E3: large-scale disturbances of the magnetic environment and electromagnetic induction.",
		"The ionosphere is a naturally ionized region overlapping the conventional atmospheric layers. It matters for plasma physics and radio propagation; it is not an EMP source-region map.",
		"The place where a disturbance originates is not necessarily the place where its effects are observed. This display does not map or rank layers by EMP production. The next chapter is an independent textbook example."
	]:
		var explanation_label := Label.new()
		explanation_label.text = explanation
		explanation_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		emp_context.add_child(explanation_label)
	var source_label := Label.new()
	source_label.text = "References: NASA Heliophysics and U.S. DOE. See desktop/README.md."
	source_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	source_label.modulate = Color("#91a4bc")
	emp_context.add_child(source_label)
	var note := Label.new()
	note.text = "NOT TO SCALE · No physical source or effects calculation. Timeline is documentary playback."
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	note.modulate = Color("#91a4bc")
	panel.add_child(note)
	var rim := CheckButton.new()
	rim.text = "Atmosphere illustration"
	rim.button_pressed = true
	rim.toggled.connect(func(value: bool): atmosphere.visible = value)
	panel.add_child(rim)
	var glow := HSlider.new()
	glow.min_value = 0.0
	glow.max_value = 2.0
	glow.step = 0.05
	glow.value = 1.15
	var glow_label := Label.new()
	glow_label.text = "Atmospheric glow (visual)"
	panel.add_child(glow_label)
	glow.value_changed.connect(func(value: float):
		rim_material.set_shader_parameter("glow_strength", value)
	)
	panel.add_child(glow)
	var clouds := CheckButton.new()
	clouds.text = "Cloud illustration"
	clouds.button_pressed = true
	clouds.toggled.connect(set_clouds)
	panel.add_child(clouds)
	var stars := CheckButton.new()
	stars.text = "Star background"
	stars.button_pressed = true
	stars.toggled.connect(set_stars)
	panel.add_child(stars)
	texture_label = Label.new()
	texture_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	texture_label.modulate = Color("#91a4bc")
	panel.add_child(texture_label)
	var camera_heading := Label.new()
	camera_heading.text = "CAMERA PRESETS"
	camera_heading.modulate = Color("#83c9e8")
	panel.add_child(camera_heading)
	cinematic_toggle = CheckButton.new()
	cinematic_toggle.text = "Follow documentary camera"
	cinematic_toggle.button_pressed = true
	cinematic_toggle.toggled.connect(set_cinematic)
	panel.add_child(cinematic_toggle)
	var presets := GridContainer.new()
	presets.columns = 2
	panel.add_child(presets)
	for preset in ["Day side", "Night side", "Terminator", "Polar"]:
		var preset_id: String = preset
		var button := Button.new()
		button.text = preset_id
		button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		button.pressed.connect(func():
			set_cinematic(false)
			camera.apply_preset(preset_id, SUN_DIRECTION)
		)
		presets.add_child(button)
	var reset := Button.new()
	reset.text = "Reset camera"
	reset.pressed.connect(func():
		set_cinematic(false)
		camera.reset_view()
	)
	panel.add_child(reset)
	var help := Label.new()
	help.text = "Drag in the 3D view to orbit. Scroll to zoom."
	help.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	panel.add_child(help)
	var quality := OptionButton.new()
	quality.add_item("Full resolution", 1)
	quality.add_item("Half resolution", 2)
	quality.item_selected.connect(func(index: int): set_quality(quality.get_item_id(index)))
	panel.add_child(quality)
	fps_label = Label.new()
	fps_label.text = "FPS: —"
	panel.add_child(fps_label)
	caption_label = Label.new()
	caption_label.add_theme_font_size_override("font_size", 18)
	caption_label.modulate = Color("#a5d9fa")
	caption_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	layout.add_child(caption_label)
	var controls := HBoxContainer.new()
	layout.add_child(controls)
	var beginning := Button.new()
	beginning.text = "Restart tour"
	beginning.pressed.connect(func(): select_chapter(0))
	controls.add_child(beginning)
	var back := Button.new()
	back.text = "Previous"
	back.pressed.connect(func(): select_chapter(playback.index - 1))
	controls.add_child(back)
	play_button = Button.new()
	play_button.text = "Play"
	play_button.pressed.connect(toggle_playback)
	controls.add_child(play_button)
	var restart := Button.new()
	restart.text = "Restart chapter"
	restart.pressed.connect(func(): select_chapter(playback.index))
	controls.add_child(restart)
	var next := Button.new()
	next.text = "Next"
	next.pressed.connect(func(): select_chapter(playback.index + 1))
	controls.add_child(next)
	chooser = OptionButton.new()
	for chapter in playback.chapters:
		chooser.add_item(chapter["title"])
	chooser.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	chooser.item_selected.connect(select_chapter)
	controls.add_child(chooser)
	timeline = HSlider.new()
	timeline.step = 0.05
	timeline.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	timeline.value_changed.connect(func(value: float):
		playback.seek(value)
		refresh()
	)
	layout.add_child(timeline)
	time_label = Label.new()
	layout.add_child(time_label)
	story_timeline = HSlider.new()
	story_timeline.step = 0.05
	story_timeline.max_value = playback.total_duration()
	story_timeline.value_changed.connect(func(value: float):
		playback.seek_story(value)
		refresh()
	)
	layout.add_child(story_timeline)
	story_time_label = Label.new()
	layout.add_child(story_time_label)

func build_world() -> void:
	var viewport := SubViewport.new()
	viewport.own_world_3d = true
	viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	viewport_container.add_child(viewport)
	var world := Node3D.new()
	viewport.add_child(world)
	var environment := WorldEnvironment.new()
	var env := Environment.new()
	var sky := Sky.new()
	sky_material = ShaderMaterial.new()
	sky_material.shader = StarShader
	sky.sky_material = sky_material
	env.sky = sky
	env.background_mode = Environment.BG_SKY
	environment.environment = env
	world.add_child(environment)
	earth_group = Node3D.new()
	world.add_child(earth_group)
	planet = make_sphere(1.0, PlanetShader)
	earth_group.add_child(planet)
	planet_material = planet.material_override as ShaderMaterial
	planet_material.set_shader_parameter("sun_direction", SUN_DIRECTION)
	load_geography()
	atmosphere = make_sphere(1.065, RimShader)
	rim_material = atmosphere.material_override as ShaderMaterial
	rim_material.set_shader_parameter("sun_direction", SUN_DIRECTION)
	earth_group.add_child(atmosphere)
	compton_lab = ComptonLab.new()
	world.add_child(compton_lab)
	radiation_exhibit = RadiationExhibit.new()
	world.add_child(radiation_exhibit)
	camera = OrbitCamera.new()
	camera.fov = 43.0
	camera.near = 0.05
	camera.far = 50.0
	world.add_child(camera)
	camera.current = true

func make_sphere(radius: float, shader: Shader) -> MeshInstance3D:
	var mesh := SphereMesh.new()
	mesh.radius = radius
	mesh.height = 2.0 * radius
	mesh.radial_segments = 96
	mesh.rings = 48
	var material := ShaderMaterial.new()
	material.shader = shader
	var instance := MeshInstance3D.new()
	instance.mesh = mesh
	instance.material_override = material
	return instance

func load_texture(path: String) -> Texture2D:
	# Import on editor launch; raw-file fallback also permits local CLI runs.
	if ResourceLoader.exists(path, "Texture2D"):
		return ResourceLoader.load(path, "Texture2D") as Texture2D
	if FileAccess.file_exists(path):
		var image := Image.load_from_file(path)
		if image != null and not image.is_empty():
			image.generate_mipmaps()
			return ImageTexture.create_from_image(image)
	return null

func load_geography() -> void:
	var clear := load_texture(CLEAR_PATH)
	var cloudy := load_texture(CLOUD_PATH)
	using_geography = clear != null and cloudy != null
	if using_geography:
		using_geography = clear.get_width() == 2048 and clear.get_height() == 1024 and cloudy.get_width() == 2048 and cloudy.get_height() == 1024
	if using_geography:
		planet_material.set_shader_parameter("surface_clear", clear)
		planet_material.set_shader_parameter("surface_cloudy", cloudy)
		texture_label.text = "Surface: NASA/GSFC SVS · Blue Marble composite. Clouds are a fixed artistic snapshot."
	else:
		texture_label.text = "Surface: procedural illustration. See desktop/README.md to install the optional NASA textures."
	planet_material.set_shader_parameter("use_geography", using_geography)
	set_clouds(clouds_visible)

func set_clouds(value: bool) -> void:
	clouds_visible = value
	if planet_material != null:
		planet_material.set_shader_parameter("show_clouds", value)

func set_stars(value: bool) -> void:
	stars_visible = value
	if sky_material != null:
		sky_material.set_shader_parameter("show_stars", value)

func set_quality(divisor: int) -> void:
	viewport_container.stretch_shrink = clampi(divisor, 1, 2)

func set_cinematic(value: bool) -> void:
	cinematic = value
	cinematic_toggle.set_pressed_no_signal(value)
	if value and ready_ok:
		refresh()

func on_view_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		if event.button_index == MOUSE_BUTTON_LEFT:
			dragging = event.pressed
		elif event.pressed and event.button_index == MOUSE_BUTTON_WHEEL_UP:
			set_cinematic(false)
			camera.zoom(0.9)
		elif event.pressed and event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			set_cinematic(false)
			camera.zoom(1.1)
	elif event is InputEventMouseMotion and dragging:
		if event.button_mask & MOUSE_BUTTON_MASK_LEFT:
			set_cinematic(false)
			camera.orbit(event.relative)
		else:
			dragging = false

func select_chapter(index: int) -> void:
	playback.select(index)
	refresh()

func toggle_playback() -> void:
	if playback.position >= playback.duration():
		playback.seek(0)
	playback.playing = not playback.playing
	refresh()

func refresh() -> void:
	if playback.index != last_index:
		var chapter: Dictionary = playback.chapters[playback.index]
		title_label.text = chapter["title"]
		kind_label.text = chapter["kind"].to_upper()
		body_label.text = chapter["body"]
		chooser.select(playback.index)
		timeline.set_block_signals(true)
		timeline.max_value = playback.duration()
		timeline.set_block_signals(false)
		last_index = playback.index
	timeline.set_value_no_signal(playback.position)
	story_timeline.set_value_no_signal(playback.elapsed())
	story_time_label.text = "Complete tour  ·  %.1f / %.1f s" % [playback.elapsed(), playback.total_duration()]
	var fraction: float = playback.position / playback.duration()
	var chapter_id: String = playback.chapters[playback.index]["id"]
	compton_lab.present(chapter_id, fraction)
	radiation_exhibit.present(chapter_id, fraction)
	atmosphere_exhibit.present(chapter_id, fraction)
	earth_group.visible = not compton_lab.visible and not radiation_exhibit.visible and (not atmosphere_exhibit.active or atmosphere_exhibit.needs_globe())
	exhibit_note.visible = atmosphere_exhibit.active or compton_lab.visible or radiation_exhibit.visible
	emp_context.visible = atmosphere_exhibit.active
	if atmosphere_exhibit.active:
		match atmosphere_exhibit.stage:
			0: view_label.text = "VIEW: PLANETARY CONTEXT"
			1: view_label.text = "VIEW: CURVED-TO-FLAT TRANSITION"
			2: view_label.text = "VIEW: COMPRESSED ATMOSPHERE"
		exhibit_note.text = atmosphere_exhibit.current_note()
	elif compton_lab.visible:
		view_label.text = "VIEW: INDEPENDENT MICROSCOPIC LAB"
		exhibit_note.text = compton_lab.current_note()
	elif radiation_exhibit.visible:
		view_label.text = "VIEW: ELECTRIC FIELDS AND LIGHT"
		exhibit_note.text = radiation_exhibit.current_note()
	else:
		view_label.text = "VIEW: EARTH FROM SPACE"
	caption_label.text = director.caption(playback.index, fraction)
	if cinematic:
		camera.set_authored_pose(director.pose(playback.index, fraction))
	play_button.text = "Pause" if playback.playing else "Play"
	time_label.text = "Chapter %d / %d  ·  %.1f / %.1f s documentary time" % [playback.index + 1, playback.chapters.size(), playback.position, playback.duration()]

func _process(delta: float) -> void:
	if not ready_ok:
		return
	if playback.playing:
		playback.tick(delta)
		refresh()
	fps_elapsed += delta
	if fps_elapsed >= 0.5:
		fps_label.text = "FPS: %d" % Engine.get_frames_per_second()
		fps_elapsed = 0.0
