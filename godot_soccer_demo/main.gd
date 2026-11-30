extends Node3D

# 15-second deterministic 60 fps showcase (900 frames)
const MAX_FRAMES := 900
const PITCH_HALF_X := 14.0
const PITCH_HALF_Z := 8.5
const GOAL_HALF_Z := 2.7
const GOAL_HEIGHT := 2.5
const GOAL_DEPTH := 1.8

var frame_count := 0
var score_orange := 0
var score_blue := 0
var goal_cooldown := 0

var ball: RigidBody3D
var camera: Camera3D
var cam_target := Vector3.ZERO
var orange_score_label: Label3D
var blue_score_label: Label3D
var timer_label: Label3D
var banner_label: Label3D
var banner_timer := 0.0

var players: Array[Dictionary] = []
var burst_particles: Array[Dictionary] = []

func _ready() -> void:
	seed(42)
	_setup_environment_and_lights()
	_build_arena()
	_build_goals()
	_build_bleachers()
	_build_scoreboards()
	_build_ball()
	_spawn_teams()
	_setup_camera()
	_reset_kickoff()

func _setup_environment_and_lights() -> void:
	var world_env := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.92, 0.94, 0.96)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.88, 0.91, 0.95)
	env.ambient_light_energy = 0.65
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	world_env.environment = env
	add_child(world_env)

	var sun := DirectionalLight3D.new()
	sun.light_energy = 1.25
	sun.light_color = Color(1.0, 0.98, 0.94)
	sun.shadow_enabled = true
	sun.shadow_bias = 0.03
	sun.rotation_degrees = Vector3(-52, -32, 0)
	add_child(sun)

	var fill := DirectionalLight3D.new()
	fill.light_energy = 0.38
	fill.light_color = Color(0.82, 0.90, 1.0)
	fill.shadow_enabled = false
	fill.rotation_degrees = Vector3(-35, 145, 0)
	add_child(fill)

func _make_pitch_texture() -> ImageTexture:
	var w := 1024
	var h := 640
	var img := Image.create(w, h, false, Image.FORMAT_RGB8)
	var grass_a := Color(0.16, 0.72, 0.24)
	var grass_b := Color(0.13, 0.65, 0.21)
	var line_c := Color(0.97, 0.98, 0.97)

	# Mown grass stripes
	for x in range(w):
		var stripe := int(x / 64) % 2
		var col := grass_a if stripe == 0 else grass_b
		for y in range(h):
			img.set_pixel(x, y, col)

	# Crisp white pitch markings
	var margin := 28
	var lw := 6
	# Outer rectangle
	_draw_rect_outline(img, margin, margin, w - 2 * margin, h - 2 * margin, lw, line_c)
	# Halfway line
	_draw_filled_rect(img, w / 2 - lw / 2, margin, lw, h - 2 * margin, line_c)
	# Center circle & spot
	_draw_circle_outline(img, w / 2, h / 2, 82, lw, line_c)
	_draw_circle_filled(img, w / 2, h / 2, 10, line_c)
	# Left & right penalty boxes
	var box_w := 165
	var box_h := 330
	var box_y := (h - box_h) / 2
	_draw_rect_outline(img, margin, box_y, box_w, box_h, lw, line_c)
	_draw_rect_outline(img, w - margin - box_w, box_y, box_w, box_h, lw, line_c)
	# 6-yard boxes
	var small_w := 62
	var small_h := 170
	var small_y := (h - small_h) / 2
	_draw_rect_outline(img, margin, small_y, small_w, small_h, lw, line_c)
	_draw_rect_outline(img, w - margin - small_w, small_y, small_w, small_h, lw, line_c)

	return ImageTexture.create_from_image(img)

func _make_tile_texture() -> ImageTexture:
	var s := 256
	var img := Image.create(s, s, false, Image.FORMAT_RGB8)
	var base := Color(0.95, 0.96, 0.97)
	var grout := Color(0.70, 0.73, 0.76)
	img.fill(base)
	for i in range(s):
		for g in range(4):
			img.set_pixel(i, g, grout)
			img.set_pixel(g, i, grout)
	return ImageTexture.create_from_image(img)

func _make_soccer_ball_texture() -> ImageTexture:
	var w := 256
	var h := 128
	var img := Image.create(w, h, false, Image.FORMAT_RGB8)
	img.fill(Color(0.97, 0.97, 0.97))
	var black := Color(0.10, 0.11, 0.13)
	var centers := [
		Vector2(32, 32), Vector2(96, 32), Vector2(160, 32), Vector2(224, 32),
		Vector2(64, 64), Vector2(128, 64), Vector2(192, 64), Vector2(0, 64),
		Vector2(32, 96), Vector2(96, 96), Vector2(160, 96), Vector2(224, 96),
	]
	for c in centers:
		_draw_circle_filled(img, int(c.x), int(c.y), 14, black)
	return ImageTexture.create_from_image(img)

func _draw_filled_rect(img: Image, x0: int, y0: int, rw: int, rh: int, col: Color) -> void:
	for x in range(max(0, x0), min(img.get_width(), x0 + rw)):
		for y in range(max(0, y0), min(img.get_height(), y0 + rh)):
			img.set_pixel(x, y, col)

func _draw_rect_outline(img: Image, x0: int, y0: int, rw: int, rh: int, t: int, col: Color) -> void:
	_draw_filled_rect(img, x0, y0, rw, t, col)
	_draw_filled_rect(img, x0, y0 + rh - t, rw, t, col)
	_draw_filled_rect(img, x0, y0, t, rh, col)
	_draw_filled_rect(img, x0 + rw - t, y0, t, rh, col)

func _draw_circle_filled(img: Image, cx: int, cy: int, r: int, col: Color) -> void:
	var r2 := r * r
	for x in range(max(0, cx - r), min(img.get_width(), cx + r + 1)):
		for y in range(max(0, cy - r), min(img.get_height(), cy + r + 1)):
			var dx := x - cx
			var dy := y - cy
			if dx * dx + dy * dy <= r2:
				img.set_pixel(x, y, col)

func _draw_circle_outline(img: Image, cx: int, cy: int, r: int, t: int, col: Color) -> void:
	var r_out := r * r
	var r_in := (r - t) * (r - t)
	for x in range(max(0, cx - r), min(img.get_width(), cx + r + 1)):
		for y in range(max(0, cy - r), min(img.get_height(), cy + r + 1)):
			var d2 := (x - cx) * (x - cx) + (y - cy) * (y - cy)
			if d2 <= r_out and d2 >= r_in:
				img.set_pixel(x, y, col)

func _add_static_box(pos: Vector3, size: Vector3, mat: Material, visible_mesh := true) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.position = pos
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	if visible_mesh:
		var mi := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = size
		mi.mesh = bm
		mi.material_override = mat
		body.add_child(mi)
	add_child(body)
	return body

func _build_arena() -> void:
	# Dark lab floor surround
	var floor_mat := StandardMaterial3D.new()
	floor_mat.albedo_color = Color(0.20, 0.22, 0.24)
	floor_mat.roughness = 0.85
	_add_static_box(Vector3(0, -0.5, 0), Vector3(44, 1.0, 30), floor_mat)

	# Vibrant green FIFA pitch plane slightly raised above dark apron
	var pitch_mat := StandardMaterial3D.new()
	pitch_mat.albedo_texture = _make_pitch_texture()
	pitch_mat.roughness = 0.88
	var pitch_mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(PITCH_HALF_X * 2.0, PITCH_HALF_Z * 2.0)
	pitch_mi.mesh = pm
	pitch_mi.position = Vector3(0, 0.015, 0)
	pitch_mi.material_override = pitch_mat
	add_child(pitch_mi)

	# White tiled AI Warehouse lab walls (back, left, right)
	var wall_mat := StandardMaterial3D.new()
	wall_mat.albedo_texture = _make_tile_texture()
	wall_mat.uv1_scale = Vector3(12, 4, 1)
	wall_mat.roughness = 0.55

	# Back wall (far side Z-)
	_add_static_box(Vector3(0, 5.5, -13.5), Vector3(42, 11.0, 0.6), wall_mat)
	# Left & right side walls behind goals
	_add_static_box(Vector3(-18.5, 5.5, 0), Vector3(0.6, 11.0, 28), wall_mat)
	_add_static_box(Vector3(18.5, 5.5, 0), Vector3(0.6, 11.0, 28), wall_mat)

	# Invisible pitch boundary colliders (keeps ball & players cleanly in play, leaving goal mouths open!)
	var phys_mat := PhysicsMaterial.new()
	phys_mat.bounce = 0.78
	var b_top := _add_static_box(Vector3(0, 2.5, -PITCH_HALF_Z - 0.3), Vector3(PITCH_HALF_X * 2.0 + 1.0, 5.0, 0.6), floor_mat, false)
	b_top.physics_material_override = phys_mat
	var b_bot := _add_static_box(Vector3(0, 2.5, PITCH_HALF_Z + 0.3), Vector3(PITCH_HALF_X * 2.0 + 1.0, 5.0, 0.6), floor_mat, false)
	b_bot.physics_material_override = phys_mat

	# End-line walls split around each goal mouth
	var side_span := PITCH_HALF_Z - GOAL_HALF_Z
	var side_center_z := GOAL_HALF_Z + side_span * 0.5
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			var w := _add_static_box(
				Vector3(sx * (PITCH_HALF_X + 0.3), 2.5, sz * side_center_z),
				Vector3(0.6, 5.0, side_span),
				floor_mat,
				false
			)
			w.physics_material_override = phys_mat

func _build_goals() -> void:
	_build_single_goal(-PITCH_HALF_X, -1.0, Color(0.98, 0.52, 0.14)) # Orange defends left
	_build_single_goal(PITCH_HALF_X, 1.0, Color(0.16, 0.56, 0.98))   # Blue defends right

func _build_single_goal(x_line: float, dir: float, color: Color) -> void:
	var frame_mat := StandardMaterial3D.new()
	frame_mat.albedo_color = color
	frame_mat.roughness = 0.35
	frame_mat.metallic = 0.15

	var net_mat := StandardMaterial3D.new()
	net_mat.albedo_color = Color(0.95, 0.97, 1.0, 0.36)
	net_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	net_mat.cull_mode = BaseMaterial3D.CULL_DISABLED

	# Front posts & crossbar
	_add_static_box(Vector3(x_line, GOAL_HEIGHT * 0.5, -GOAL_HALF_Z), Vector3(0.22, GOAL_HEIGHT, 0.22), frame_mat)
	_add_static_box(Vector3(x_line, GOAL_HEIGHT * 0.5, GOAL_HALF_Z), Vector3(0.22, GOAL_HEIGHT, 0.22), frame_mat)
	_add_static_box(Vector3(x_line, GOAL_HEIGHT, 0), Vector3(0.22, 0.22, GOAL_HALF_Z * 2.0 + 0.22), frame_mat)

	# Back support & net panels
	var x_back := x_line + dir * GOAL_DEPTH
	_add_static_box(Vector3(x_back, GOAL_HEIGHT * 0.45, 0), Vector3(0.12, GOAL_HEIGHT * 0.9, GOAL_HALF_Z * 2.0), net_mat)
	_add_static_box(Vector3(x_line + dir * GOAL_DEPTH * 0.5, GOAL_HEIGHT * 0.45, -GOAL_HALF_Z), Vector3(GOAL_DEPTH, GOAL_HEIGHT * 0.9, 0.08), net_mat)
	_add_static_box(Vector3(x_line + dir * GOAL_DEPTH * 0.5, GOAL_HEIGHT * 0.45, GOAL_HALF_Z), Vector3(GOAL_DEPTH, GOAL_HEIGHT * 0.9, 0.08), net_mat)
	_add_static_box(Vector3(x_line + dir * GOAL_DEPTH * 0.5, GOAL_HEIGHT, 0), Vector3(GOAL_DEPTH, 0.08, GOAL_HALF_Z * 2.0), net_mat)

func _build_bleachers() -> void:
	# Cute AI Warehouse style bleachers along the far sideline with mini cube spectators!
	var bench_mat := StandardMaterial3D.new()
	bench_mat.albedo_color = Color(0.18, 0.52, 0.92)
	bench_mat.roughness = 0.45
	var step_mat := StandardMaterial3D.new()
	step_mat.albedo_color = Color(0.92, 0.94, 0.96)

	for row in range(3):
		var z_pos := -10.2 - row * 0.95
		var y_pos := 0.35 + row * 0.65
		_add_static_box(Vector3(0, y_pos, z_pos), Vector3(24.0, 0.16, 0.62), bench_mat)
		_add_static_box(Vector3(0, y_pos - 0.28, z_pos + 0.15), Vector3(24.0, 0.12, 0.45), step_mat)

	# Mini cube spectators sitting in the stands
	var spec_colors := [
		Color(0.58, 0.35, 0.92),
		Color(0.90, 0.22, 0.58),
		Color(0.20, 0.78, 0.65),
		Color(0.96, 0.72, 0.18),
		Color(0.45, 0.48, 0.54),
	]
	for i in range(10):
		var row := i % 3
		var x_pos := -10.0 + i * 2.2 + randf_range(-0.3, 0.3)
		var z_pos := -10.2 - row * 0.95
		var y_pos := 0.76 + row * 0.65
		var spec := _create_cube_character_visual(spec_colors[i % spec_colors.size()], 0.62)
		spec.position = Vector3(x_pos, y_pos, z_pos)
		add_child(spec)

func _build_scoreboards() -> void:
	var board_mat := StandardMaterial3D.new()
	board_mat.albedo_color = Color(0.06, 0.07, 0.08)
	board_mat.roughness = 0.3

	# Orange wall scoreboard (left wall)
	_add_static_box(Vector3(-18.1, 4.6, 0), Vector3(0.25, 2.5, 4.2), board_mat)
	orange_score_label = Label3D.new()
	orange_score_label.text = "0"
	orange_score_label.font_size = 240
	orange_score_label.modulate = Color(1.0, 0.62, 0.22)
	orange_score_label.position = Vector3(-17.92, 4.6, 0)
	orange_score_label.rotation_degrees = Vector3(0, 90, 0)
	add_child(orange_score_label)

	# Blue wall scoreboard (right wall)
	_add_static_box(Vector3(18.1, 4.6, 0), Vector3(0.25, 2.5, 4.2), board_mat)
	blue_score_label = Label3D.new()
	blue_score_label.text = "0"
	blue_score_label.font_size = 240
	blue_score_label.modulate = Color(0.28, 0.68, 1.0)
	blue_score_label.position = Vector3(17.92, 4.6, 0)
	blue_score_label.rotation_degrees = Vector3(0, -90, 0)
	add_child(blue_score_label)

	# Center back-wall match clock & title
	_add_static_box(Vector3(0, 5.8, -13.1), Vector3(6.2, 2.0, 0.25), board_mat)
	timer_label = Label3D.new()
	timer_label.text = "00:00"
	timer_label.font_size = 180
	timer_label.modulate = Color(0.98, 0.99, 1.0)
	timer_label.position = Vector3(0, 5.8, -12.92)
	add_child(timer_label)

	# Floating Goal Banner (hidden until goal)
	banner_label = Label3D.new()
	banner_label.text = ""
	banner_label.font_size = 220
	banner_label.outline_size = 22
	banner_label.outline_modulate = Color(0.05, 0.06, 0.08)
	banner_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	banner_label.position = Vector3(0, 4.5, 0)
	add_child(banner_label)

func _create_cube_character_visual(color: Color, size := 1.05) -> Node3D:
	var root := Node3D.new()

	var body_mat := StandardMaterial3D.new()
	body_mat.albedo_color = color
	body_mat.roughness = 0.42

	var body_mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(size, size, size)
	body_mi.mesh = bm
	body_mi.material_override = body_mat
	root.add_child(body_mi)

	# Expressive white eyes + dark pupils on front (+Z local)
	var white_mat := StandardMaterial3D.new()
	white_mat.albedo_color = Color(0.99, 0.99, 0.99)
	var pupil_mat := StandardMaterial3D.new()
	pupil_mat.albedo_color = Color(0.06, 0.07, 0.09)

	for sx in [-1.0, 1.0]:
		var eye := MeshInstance3D.new()
		var em := SphereMesh.new()
		em.radius = size * 0.14
		em.height = size * 0.28
		eye.mesh = em
		eye.material_override = white_mat
		eye.position = Vector3(sx * size * 0.22, size * 0.14, size * 0.48)
		root.add_child(eye)

		var pupil := MeshInstance3D.new()
		var pm := SphereMesh.new()
		pm.radius = size * 0.075
		pm.height = size * 0.15
		pupil.mesh = pm
		pupil.material_override = pupil_mat
		pupil.position = Vector3(sx * size * 0.22, size * 0.14, size * 0.57)
		root.add_child(pupil)

		# Determined eyebrow
		var brow := MeshInstance3D.new()
		var brm := BoxMesh.new()
		brm.size = Vector3(size * 0.24, size * 0.055, size * 0.06)
		brow.mesh = brm
		brow.material_override = pupil_mat
		brow.position = Vector3(sx * size * 0.22, size * 0.30, size * 0.51)
		brow.rotation_degrees = Vector3(0, 0, -sx * 14.0)
		root.add_child(brow)

	return root

func _build_ball() -> void:
	ball = RigidBody3D.new()
	ball.mass = 0.48
	ball.linear_damp = 0.42
	ball.angular_damp = 0.45
	var pmat := PhysicsMaterial.new()
	pmat.bounce = 0.76
	pmat.friction = 0.55
	ball.physics_material_override = pmat

	var col := CollisionShape3D.new()
	var sp := SphereShape3D.new()
	sp.radius = 0.52
	col.shape = sp
	ball.add_child(col)

	var mi := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = 0.52
	sm.height = 1.04
	mi.mesh = sm
	var mat := StandardMaterial3D.new()
	mat.albedo_texture = _make_soccer_ball_texture()
	mat.roughness = 0.4
	mi.material_override = mat
	ball.add_child(mi)

	add_child(ball)

func _spawn_teams() -> void:
	# 3v3: Orange (attacks +X) vs Blue (attacks -X)
	var specs := [
		{"team": "orange", "role": "gk", "home": Vector3(-12.2, 0.65, 0.0), "color": Color(0.98, 0.52, 0.14)},
		{"team": "orange", "role": "striker", "home": Vector3(-3.2, 0.65, -2.0), "color": Color(1.0, 0.58, 0.18)},
		{"team": "orange", "role": "support", "home": Vector3(-5.8, 0.65, 3.0), "color": Color(0.95, 0.46, 0.10)},
		{"team": "blue", "role": "gk", "home": Vector3(12.2, 0.65, 0.0), "color": Color(0.16, 0.56, 0.98)},
		{"team": "blue", "role": "striker", "home": Vector3(3.2, 0.65, 2.0), "color": Color(0.22, 0.62, 1.0)},
		{"team": "blue", "role": "support", "home": Vector3(5.8, 0.65, -3.0), "color": Color(0.12, 0.48, 0.92)},
	]

	for s in specs:
		var body := RigidBody3D.new()
		body.mass = 2.6
		body.linear_damp = 3.2
		body.angular_damp = 8.0
		body.axis_lock_angular_x = true
		body.axis_lock_angular_z = true
		body.position = s["home"]

		var col := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(1.12, 1.12, 1.12)
		col.shape = box
		body.add_child(col)

		var visual := _create_cube_character_visual(s["color"], 1.12)
		body.add_child(visual)
		add_child(body)

		players.append({
			"body": body,
			"visual": visual,
			"team": s["team"],
			"role": s["role"],
			"home": s["home"],
			"kick_cd": 0.0,
		})

func _setup_camera() -> void:
	camera = Camera3D.new()
	camera.fov = 42.0
	add_child(camera)
	camera.look_at_from_position(Vector3(0, 14.5, 19.5), Vector3(0, 0.8, 0))
	camera.current = true

func _reset_kickoff() -> void:
	ball.linear_velocity = Vector3(randf_range(-1.8, 1.8), 2.5, randf_range(-2.2, 2.2))
	ball.angular_velocity = Vector3.ZERO
	ball.position = Vector3(0, 1.6, 0)
	for p in players:
		var b: RigidBody3D = p["body"]
		b.position = p["home"]
		b.linear_velocity = Vector3.ZERO
		b.angular_velocity = Vector3.ZERO

func _spawn_goal_burst(pos: Vector3, color: Color) -> void:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.roughness = 0.3
	for i in range(28):
		var mi := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(0.24, 0.24, 0.24)
		mi.mesh = bm
		mi.material_override = mat
		mi.position = pos + Vector3(0, 0.8, 0)
		add_child(mi)
		burst_particles.append({
			"node": mi,
			"vel": Vector3(randf_range(-7.5, 7.5), randf_range(4.0, 10.5), randf_range(-7.5, 7.5)),
			"life": 1.3,
		})

func _physics_process(delta: float) -> void:
	frame_count += 1
	if frame_count >= MAX_FRAMES:
		get_tree().quit()
		return

	# Update match clock on wall
	var sec := int(frame_count / 60.0)
	timer_label.text = "%02d:%02d" % [sec / 60, sec % 60]

	if banner_timer > 0.0:
		banner_timer -= delta
		if banner_timer <= 0.0:
			banner_label.text = ""

	if goal_cooldown > 0:
		goal_cooldown -= 1
		if goal_cooldown == 0:
			_reset_kickoff()
	else:
		_step_players(delta)
		_check_goals()

	_update_particles(delta)
	_update_camera(delta)

func _step_players(delta: float) -> void:
	var bpos := ball.position
	for p in players:
		var b: RigidBody3D = p["body"]
		var vis: Node3D = p["visual"]
		var team: String = p["team"]
		var role: String = p["role"]
		var attack_x := PITCH_HALF_X if team == "orange" else -PITCH_HALF_X
		var goal_pos := Vector3(attack_x, 0.6, 0.0)

		if p["kick_cd"] > 0.0:
			p["kick_cd"] -= delta

		var target := Vector3.ZERO
		var max_force := 34.0

		if role == "gk":
			var gx := -PITCH_HALF_X + 1.4 if team == "orange" else PITCH_HALF_X - 1.4
			var gz := clampf(bpos.z * 0.72, -GOAL_HALF_Z + 0.5, GOAL_HALF_Z - 0.5)
			target = Vector3(gx, 0.65, gz)
			max_force = 40.0
		elif role == "striker":
			# Approach slightly behind ball relative to opponent goal so kicks go forward!
			var to_goal := (goal_pos - bpos)
			to_goal.y = 0.0
			var dir_g := to_goal.normalized() if to_goal.length() > 0.1 else Vector3(1, 0, 0)
			target = bpos - dir_g * 0.85
			max_force = 38.0
		else:
			# Support / defender: tracks ball when on own half, otherwise makes attacking run
			var own_half := (team == "orange" and bpos.x < 2.0) or (team == "blue" and bpos.x > -2.0)
			if own_half:
				target = bpos
				max_force = 35.0
			else:
				var wing_z := 3.6 if bpos.z < 0.0 else -3.6
				target = Vector3(clampf(bpos.x + (3.5 if team == "orange" else -3.5), -10.5, 10.5), 0.65, wing_z)
				max_force = 30.0

		var diff := target - b.position
		diff.y = 0.0
		if diff.length() > 0.25:
			var move_dir := diff.normalized()
			b.apply_central_force(move_dir * max_force)

		# Face toward ball smoothly
		var look_vec := bpos - b.position
		look_vec.y = 0.0
		if look_vec.length() > 0.2:
			var desired_yaw := atan2(look_vec.x, look_vec.z)
			b.rotation.y = lerp_angle(b.rotation.y, desired_yaw, delta * 9.0)

		# Playful hopping wobble while running (AI Warehouse charm!)
		var spd := Vector2(b.linear_velocity.x, b.linear_velocity.z).length()
		var hop: float = absf(sin(frame_count * 0.22 + float(b.get_instance_id() % 7))) * clampf(spd * 0.035, 0.0, 0.16)
		vis.position.y = hop
		vis.scale = Vector3(1.0 - hop * 0.35, 1.0 + hop * 0.5, 1.0 - hop * 0.35)

		# Impulse kick when close to the ball
		var dist_ball := b.position.distance_to(bpos)
		if dist_ball < 1.55 and p["kick_cd"] <= 0.0:
			var kick_dir := (goal_pos + Vector3(0, 0, randf_range(-1.6, 1.6)) - bpos)
			kick_dir.y = 0.0
			kick_dir = kick_dir.normalized()
			var power := randf_range(8.5, 13.5) if role != "gk" else 14.0
			ball.apply_central_impulse(kick_dir * power + Vector3(0, randf_range(1.6, 3.2), 0))
			p["kick_cd"] = 0.45

func _check_goals() -> void:
	if absf(ball.position.z) < GOAL_HALF_Z:
		if ball.position.x > PITCH_HALF_X + 0.55:
			score_orange += 1
			orange_score_label.text = str(score_orange)
			banner_label.text = "ORANGE SCORES!  %d - %d" % [score_orange, score_blue]
			banner_label.modulate = Color(1.0, 0.62, 0.22)
			banner_timer = 1.6
			_spawn_goal_burst(ball.position, Color(1.0, 0.56, 0.16))
			goal_cooldown = 75
		elif ball.position.x < -PITCH_HALF_X - 0.55:
			score_blue += 1
			blue_score_label.text = str(score_blue)
			banner_label.text = "BLUE SCORES!  %d - %d" % [score_orange, score_blue]
			banner_label.modulate = Color(0.28, 0.68, 1.0)
			banner_timer = 1.6
			_spawn_goal_burst(ball.position, Color(0.22, 0.62, 1.0))
			goal_cooldown = 75

func _update_particles(delta: float) -> void:
	for i in range(burst_particles.size() - 1, -1, -1):
		var pt := burst_particles[i]
		pt["life"] -= delta
		var n: MeshInstance3D = pt["node"]
		if pt["life"] <= 0.0:
			n.queue_free()
			burst_particles.remove_at(i)
		else:
			pt["vel"].y -= 18.0 * delta
			n.position += pt["vel"] * delta
			if n.position.y < 0.12:
				n.position.y = 0.12
				pt["vel"].y = absf(pt["vel"].y) * 0.45
			n.rotate_x(delta * 5.0)
			n.rotate_y(delta * 6.0)

func _update_camera(delta: float) -> void:
	# Smooth broadcast camera tracking the ball + gentle dynamic zoom
	var desired_target := Vector3(
		clampf(ball.position.x * 0.48, -6.5, 6.5),
		0.7,
		clampf(ball.position.z * 0.32, -2.5, 2.5)
	)
	cam_target = cam_target.lerp(desired_target, delta * 3.8)
	var zoom_in: float = 1.0 - clampf(absf(ball.position.x) / PITCH_HALF_X * 0.14, 0.0, 0.16)
	var desired_pos := Vector3(
		cam_target.x * 0.72,
		13.2 * zoom_in,
		18.2 * zoom_in
	)
	camera.position = camera.position.lerp(desired_pos, delta * 3.2)
	camera.look_at(cam_target)
