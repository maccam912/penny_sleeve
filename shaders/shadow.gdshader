shader_type canvas_item;
// The soft shadow under a card or pack.
uniform vec2 half_size = vec2(240.0, 336.0);
uniform float blur = 30.0;
uniform float corner = 20.0;
varying vec2 p;

void vertex() {
	VERTEX = (UV - 0.5) * 2.0 * (half_size + blur * 1.5);
	p = VERTEX;
}

void fragment() {
	vec2 q = abs(p) - half_size + corner;
	float d = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - corner;
	COLOR = vec4(0.0, 0.0, 0.0, smoothstep(blur, -blur, d) * COLOR.a);
}
