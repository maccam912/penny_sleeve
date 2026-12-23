shader_type canvas_item;
render_mode blend_add;
// Light coming from behind a card.
uniform vec4 tint : source_color = vec4(1.0, 0.8, 0.4, 1.0);
uniform float power = 0.0;
uniform float spin = 0.0;
uniform float beams = 1.0;

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float a = atan(p.y, p.x);
	float shafts = 0.5 + 0.5 * sin(a * 9.0 + spin) * sin(a * 5.0 - spin * 0.7);
	shafts = mix(1.0, pow(shafts, 1.6) * 1.7, beams);
	float fall = pow(max(0.0, 1.0 - r), 1.7);
	COLOR = vec4(tint.rgb * (shafts * fall * 0.9 + pow(max(0.0, 1.0 - r * 1.25), 3.0) * 0.8) * power, 1.0);
}
