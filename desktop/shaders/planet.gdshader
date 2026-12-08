shader_type spatial;
render_mode unshaded, cull_back;

// Decorative planetary rendering: no environmental field or exposure model.
uniform sampler2D surface_clear : source_color, filter_linear_mipmap, repeat_enable, hint_default_white;
uniform sampler2D surface_cloudy : source_color, filter_linear_mipmap, repeat_enable, hint_default_white;
uniform bool use_geography = false;
uniform bool show_clouds = true;
uniform vec3 sun_direction = vec3(-0.65, 0.55, 0.8);

float hash3(vec3 p) {
	return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453);
}
float noise3(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f*f*(3.0-2.0*f);
	return mix(
		mix(mix(hash3(i),hash3(i+vec3(1,0,0)),f.x),
		    mix(hash3(i+vec3(0,1,0)),hash3(i+vec3(1,1,0)),f.x),f.y),
		mix(mix(hash3(i+vec3(0,0,1)),hash3(i+vec3(1,0,1)),f.x),
		    mix(hash3(i+vec3(0,1,1)),hash3(i+vec3(1,1,1)),f.x),f.y),f.z);
}
void fragment() {
	float u = UV.x * 6.2831853;
	float v = UV.y * 3.14159265;
	vec3 s = vec3(sin(v)*cos(u), cos(v), sin(v)*sin(u));
	vec3 base;
	if (use_geography) {
		base = show_clouds ? texture(surface_cloudy, UV).rgb : texture(surface_clear, UV).rgb;
	} else {
		float pattern = sin(4.0*s.x+2.0*s.z) + 0.6*cos(7.0*s.y-3.0*s.z)
			+ 0.35*sin(12.0*s.z+4.0*s.x) + 0.35*noise3(s*12.0);
		float land = smoothstep(0.15, 0.40, pattern);
		vec3 ocean = vec3(0.025, 0.19, 0.38);
		vec3 terrain = mix(vec3(0.11, 0.34, 0.22), vec3(0.43, 0.40, 0.22), smoothstep(0.4,1.3,pattern));
		base = mix(ocean, terrain, land);
		base = mix(base, vec3(0.72,0.83,0.9), smoothstep(0.89,0.97,abs(s.y)));
		if (show_clouds) {
			float cloud = 0.65*noise3(s*10.0+vec3(1.0,2.0,3.0)) + 0.35*noise3(s*27.0);
			base = mix(base, vec3(0.9,0.93,0.97), 0.78*smoothstep(0.56,0.78,cloud));
		}
	}
	// The lamp is fixed in world coordinates, not attached to the camera.
	vec3 light_dir = normalize((VIEW_MATRIX * vec4(sun_direction, 0.0)).xyz);
	float incidence = dot(normalize(NORMAL), light_dir);
	float day = smoothstep(-0.12, 0.22, incidence);
	float diffuse = 0.50 + 0.50*max(incidence, 0.0);
	ALBEDO = base * mix(0.075, diffuse, day);
}
