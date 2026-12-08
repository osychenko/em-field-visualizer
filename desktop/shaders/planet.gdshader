shader_type spatial;
render_mode unshaded, cull_back;

// Stylized surface, deliberately not a geographic map.
void fragment() {
	// VERTEX is in view space in the fragment stage; use interpolated UVs
	// instead to keep the surface pattern attached to the planet.
	float u = UV.x * 6.2831853;
	float v = UV.y * 3.14159265;
	vec3 s = vec3(sin(v)*cos(u), cos(v), sin(v)*sin(u));
	float pattern = sin(4.0*s.x+2.0*s.z) + 0.6*cos(7.0*s.y-3.0*s.z)
		+ 0.35*sin(12.0*s.z+4.0*s.x);
	float land = smoothstep(0.15, 0.40, pattern);
	vec3 ocean = vec3(0.025, 0.19, 0.38);
	vec3 terrain = mix(vec3(0.11, 0.34, 0.22), vec3(0.43, 0.40, 0.22), smoothstep(0.4,1.3,pattern));
	vec3 base = mix(ocean, terrain, land);
	base = mix(base, vec3(0.72,0.83,0.9), smoothstep(0.89,0.97,abs(s.y)));
	float light = max(dot(normalize(NORMAL), normalize(vec3(-0.65,0.55,0.8))), 0.0);
	ALBEDO = base * (0.25 + 0.75 * light);
}
