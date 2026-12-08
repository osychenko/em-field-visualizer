extends Node

const Playback = preload("res://scripts/playback.gd")
const OrbitCamera = preload("res://scripts/orbit_camera.gd")
const PlanetShader = preload("res://shaders/planet.gdshader")
const RimShader = preload("res://shaders/atmosphere.gdshader")

var playback = Playback.new()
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

func _ready() -> void:
	if not playback.load_content():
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
	subtitle.text = "Interactive scientific documentary · Phase 21A · schematic foundation"
	layout.add_child(subtitle)
	var content := HBoxContainer.new()
	content.size_flags_vertical = Control.SIZE_EXPAND_FILL
	content.add_theme_constant_override("separation", 16)
	layout.add_child(content)
	viewport_container = SubViewportContainer.new()
	viewport_container.stretch = true
	viewport_container.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	viewport_container.size_flags_vertical = Control.SIZE_EXPAND_FILL
	viewport_container.custom_minimum_size = Vector2(280, 260)
	content.add_child(viewport_container)
	viewport_container.gui_input.connect(on_view_input)
	viewport_container.mouse_exited.connect(func(): dragging = false)
	var panel := VBoxContainer.new()
	panel.custom_minimum_size.x = 320
	panel.add_theme_constant_override("separation", 12)
	content.add_child(panel)
	kind_label = Label.new()
	kind_label.modulate = Color("#83c9e8")
	panel.add_child(kind_label)
	title_label = Label.new()
	title_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	title_label.add_theme_font_size_override("font_size", 24)
	panel.add_child(title_label)
	body_label = Label.new()
	body_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	body_label.custom_minimum_size.x = 310
	panel.add_child(body_label)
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
	var reset := Button.new()
	reset.text = "Reset camera"
	reset.pressed.connect(func(): camera.reset_view())
	panel.add_child(reset)
	var help := Label.new()
	help.text = "Drag in the 3D view to orbit. Scroll to zoom."
	help.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	panel.add_child(help)
	var controls := HBoxContainer.new()
	layout.add_child(controls)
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

func build_world() -> void:
	var viewport := SubViewport.new()
	viewport.own_world_3d = true
	viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	viewport_container.add_child(viewport)
	var world := Node3D.new()
	viewport.add_child(world)
	var environment := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("#080e1a")
	environment.environment = env
	world.add_child(environment)
	planet = make_sphere(1.0, PlanetShader)
	world.add_child(planet)
	atmosphere = make_sphere(1.035, RimShader)
	world.add_child(atmosphere)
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
	mesh.radial_segments = 64
	mesh.rings = 32
	var material := ShaderMaterial.new()
	material.shader = shader
	var instance := MeshInstance3D.new()
	instance.mesh = mesh
	instance.material_override = material
	return instance

func on_view_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		if event.button_index == MOUSE_BUTTON_LEFT:
			dragging = event.pressed
		elif event.pressed and event.button_index == MOUSE_BUTTON_WHEEL_UP:
			camera.zoom(0.9)
		elif event.pressed and event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			camera.zoom(1.1)
	elif event is InputEventMouseMotion and dragging:
		if event.button_mask & MOUSE_BUTTON_MASK_LEFT:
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
	play_button.text = "Pause" if playback.playing else "Play"
	time_label.text = "Chapter %d / %d  ·  %.1f / %.1f s documentary time" % [playback.index + 1, playback.chapters.size(), playback.position, playback.duration()]

func _process(delta: float) -> void:
	if ready_ok and playback.playing:
		playback.tick(delta)
		refresh()
