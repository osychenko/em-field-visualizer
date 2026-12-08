shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_back;

uniform vec3 sun_direction = vec3(-0.65, 0.55, 0.8);

void fragment() {
	vec3 n = normalize(NORMAL);
	float rim = pow(1.0 - clamp(abs(dot(n, normalize(VIEW))), 0.0, 1.0), 3.0);
	vec3 light_dir = normalize((VIEW_MATRIX * vec4(sun_direction, 0.0)).xyz);
	float daylight = smoothstep(-0.18, 0.25, dot(n, light_dir));
	ALBEDO = mix(vec3(0.13, 0.25, 0.55), vec3(0.25, 0.66, 1.0), daylight);
	ALPHA = rim * mix(0.14, 0.72, daylight);
}
