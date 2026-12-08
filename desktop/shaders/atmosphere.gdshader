shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_back;

// Decorative limb bloom, independent of physical atmospheric properties.
// Fade at the silhouette to avoid a hard outer shell boundary.
uniform vec3 sun_direction = vec3(-0.65, 0.55, 0.8);
uniform float glow_strength : hint_range(0.0, 2.0) = 1.15;

void fragment() {
	vec3 n = normalize(NORMAL);
	float mu = clamp(dot(n, normalize(VIEW)), 0.0, 1.0);
	float outer_fade = smoothstep(0.0, 0.18, mu);
	float limb = pow(1.0 - mu, 4.0) * outer_fade;
	vec3 light_dir = normalize((VIEW_MATRIX * vec4(sun_direction, 0.0)).xyz);
	float daylight = smoothstep(-0.25, 0.35, dot(n, light_dir));
	ALBEDO = mix(vec3(0.10, 0.25, 0.60), vec3(0.28, 0.72, 1.0), daylight);
	ALPHA = clamp(limb * glow_strength * mix(0.13, 1.0, daylight), 0.0, 1.0);
}
