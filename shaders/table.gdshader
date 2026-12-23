shader_type canvas_item;
// The tabletop under a lamp that leans with the phone.
uniform sampler2D surface : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D surface_next : source_color, filter_linear_mipmap, repeat_enable;
uniform float blend = 0.0;
uniform vec2 screen = vec2(720.0, 1280.0);
uniform vec4 glow : source_color = vec4(0.4, 0.5, 0.8, 1.0);
uniform vec2 tilt = vec2(0.0);
uniform vec2 lamp = vec2(0.5, 0.46);
uniform float dim = 1.0;
uniform vec4 sweep_color : source_color = vec4(0.8, 0.9, 1.0, 1.0);
uniform float sweep = -1.0;         // light sliding over the table, 0 to 1
varying vec2 p;

void vertex() {
	VERTEX = UV * screen;
	p = VERTEX;
}

void fragment() {
	vec2 uv = p / vec2(720.0, max(1440.0, screen.y)) + tilt * 0.006;
	vec3 wood = mix(texture(surface, uv).rgb, texture(surface_next, uv).rgb, blend);
	vec2 q = (p / screen - lamp - tilt * vec2(0.16, 0.10)) * vec2(1.0, screen.y / screen.x);
	float pool = exp(-dot(q, q) * 1.9);
	vec3 color = wood * (0.36 + 1.05 * pool);
	color += wood * glow.rgb * pool * 0.55 + glow.rgb * pool * 0.028;
	if (sweep >= 0.0) {
		float d = dot(p / screen, vec2(0.75, 0.45)) - mix(-0.35, 1.55, sweep);
		color += (wood * 3.2 + 0.05) * sweep_color.rgb * exp(-pow(d / 0.13, 2.0)) * smoothstep(0.0, 0.12, sweep) * smoothstep(1.0, 0.8, sweep);
	}
	vec2 v = p / screen - 0.5;
	color *= 1.0 - dot(v, v) * 0.9;
	COLOR = vec4(color * dim, 1.0);
}
