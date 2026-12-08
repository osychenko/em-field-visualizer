shader_type sky;

uniform bool show_stars = true;

float hash2(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

void sky() {
	vec3 background = vec3(0.008, 0.013, 0.025);
	if (show_stars) {
		// Artistic fixed star field; not a catalogue or astronomical coordinates.
		vec2 uv = vec2(atan(EYEDIR.z, EYEDIR.x)/6.2831853 + 0.5,
			asin(clamp(EYEDIR.y, -1.0, 1.0))/3.14159265 + 0.5);
		vec2 tile = uv * vec2(192.0,96.0);
		vec2 cell = floor(tile);
		vec2 offset = vec2(hash2(cell+vec2(17,9)),hash2(cell+vec2(3,29))) * 0.5 + 0.25;
		float seed = hash2(cell);
		float d = length(fract(tile)-offset);
		float star = (1.0-smoothstep(0.025,0.085,d))*step(0.91,seed);
		background += star * mix(vec3(0.52,0.67,1.0),vec3(1.0,0.91,0.70),hash2(cell+vec2(5,11)));
	}
	COLOR = background;
}
