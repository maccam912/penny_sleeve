shader_type canvas_item;
// The picture on a box, three layers deep.
uniform sampler2D scene : source_color, filter_linear_mipmap;
uniform sampler2D hero : source_color, filter_linear_mipmap;
uniform sampler2D title : source_color, filter_linear_mipmap;
uniform vec2 panel_size = vec2(672.0, 225.0);
uniform vec4 accent : source_color = vec4(1.0);
uniform vec2 tilt = vec2(0.0);
uniform float dim = 1.0;
uniform float press = 0.0;
uniform float lift = 0.0;           // room under the title for the label
varying vec2 p;

void vertex() {
	VERTEX = UV * panel_size;
	p = VERTEX;
}

vec4 inside(sampler2D picture, vec2 uv) {
	vec4 c = texture(picture, uv);
	vec2 edge = step(vec2(0.0), uv) * step(uv, vec2(1.0));
	return vec4(c.rgb, c.a * edge.x * edge.y);
}

void fragment() {
	// Pictures are 1400 x 470, a little bigger than the panel, and anchored at the bottom.
	float scale = 0.5;
	vec2 full = vec2(1400.0, 470.0) * scale;
	vec2 q = vec2(p.x + (full.x - panel_size.x) * 0.5, p.y + full.y - panel_size.y);
	vec2 uv = q / full;
	vec3 color = texture(scene, uv + tilt * vec2(0.018, 0.03)).rgb;
	vec4 things = inside(hero, uv - tilt * vec2(0.011, 0.018));
	color = mix(color, things.rgb, things.a);
	vec4 words = inside(title, uv + vec2(-13.0 / full.x, lift / full.y) - tilt * vec2(0.004, 0.008));
	color = mix(color, words.rgb, words.a);
	float band = exp(-pow((dot(uv - 0.5, vec2(0.95, 0.3)) - tilt.x * 0.7) / 0.10, 2.0));
	color += band * 0.07;
	vec2 c = abs(p - panel_size * 0.5) - panel_size * 0.5 + 18.0;
	float d = length(max(c, 0.0)) + min(max(c.x, c.y), 0.0) - 18.0;
	float line = smoothstep(-3.6, -2.4, d) * 0.85;
	color = mix(color, accent.rgb * (0.65 + band * 0.8 + 0.25 * (1.0 - uv.y)), line);
	color += press * 0.10;
	COLOR = vec4(color * dim, clamp(0.5 - d / max(fwidth(d), 0.001), 0.0, 1.0) * COLOR.a);
}
