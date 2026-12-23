shader_type canvas_item;
// A foil wrapper: it hangs, creases, catches the light, tears where the thumb went and crumples.

uniform sampler2D print_tex : source_color, filter_linear_mipmap;
uniform sampler2D crease : filter_linear_mipmap, repeat_enable;
uniform vec2 pack_size = vec2(400.0, 600.0);
uniform int part = 0;               // 0 whole or front, 1 the torn strip, 2 the inside of the back
uniform float tear[41];             // height of the tear, from one side to the other
uniform vec2 torn = vec2(2.0, -2.0);  // how far across it has torn, from and to
uniform float pull = 0.0;           // how far the strip has been pulled up
uniform vec2 sway = vec2(0.0);      // speed under the thumb
uniform vec2 grab = vec2(0.5, 0.2);
uniform vec2 light = vec2(0.0);
uniform vec2 turn = vec2(0.0);
uniform float wrinkle = 0.35;
uniform float crumple = 0.0;
uniform float dim = 1.0;
uniform float empty = 0.0;          // 1 once the cards are out and the wrapper goes flat
uniform float seed = 0.0;

varying vec3 where;
varying float curl_side;
varying float lifted;

float line_at(float x) {
	float s = clamp(x, 0.0, 1.0) * 40.0;
	int i = int(floor(s));
	return mix(tear[i], tear[min(i + 1, 40)], fract(s));
}

float jag(float x) {
	return (abs(fract(x * 23.0) - 0.5) - 0.25) * 0.007 + sin(x * 97.0) * 0.0022 + sin(x * 211.0 + 1.3) * 0.0016;
}

void vertex() {
	vec2 uv = UV;
	vec3 p = vec3((uv - 0.5) * pack_size, 0.0);
	// Cloth-like lag away from the thumb.
	vec2 off = (uv - grab) * vec2(0.6, 1.0);
	float reach = dot(off, off);
	p.xy -= sway * reach * 0.9;
	p.z += dot(sway, off) * 0.35;
	curl_side = 1.0;
	lifted = 0.0;
	if (part == 1) {
		// The strip peels back from whatever is still attached.
		float cut = line_at(uv.x);
		float left = torn.x > 0.02 ? uv.x - torn.x : 9.0;
		float right = torn.y < 0.98 ? torn.y - uv.x : 9.0;
		float loose = clamp(min(left, right), 0.0, 1.0);
		float hinge = left < right ? torn.x : torn.y;
		float way = left < right ? 1.0 : -1.0;
		if (min(left, right) > 5.0) {
			loose = 0.0;
		}
		float radius = 0.42;
		float bend = min(loose / radius, 2.7);
		float along = sin(bend) * radius;
		float rise = (1.0 - cos(bend)) * radius;
		if (loose > 0.0) {
			p.x = (hinge + way * along - 0.5) * pack_size.x;
			p.y -= rise * pack_size.x * 0.55 * (0.5 + pull) + loose * loose * pack_size.x * 0.16;
			p.x += (cut - uv.y) * way * bend * 40.0;
			p.z -= rise * pack_size.x;
			curl_side = cos(bend);
			lifted = clamp(loose * 4.0, 0.0, 1.0);
		}
	}
	if (crumple > 0.0) {
		float k = crumple;
		vec2 c = uv - 0.5;
		float n = sin(uv.x * 21.0 + seed) * cos(uv.y * 17.0 + seed * 2.0) + sin(uv.y * 31.0 + uv.x * 13.0) * 0.5;
		float r = length(c * vec2(1.0, 1.4)) + 0.0001;
		vec2 ball = c / r * (0.13 + 0.05 * n) * min(1.0, r * 2.6);
		p.xy = mix(p.xy, ball * vec2(pack_size.x * 1.15), smoothstep(0.0, 1.0, k));
		p.xy += vec2(sin(uv.y * 14.0 + seed), cos(uv.x * 12.0 + seed)) * 26.0 * sin(k * 3.14159);
	}
	float cy = cos(turn.y), sy = sin(turn.y), cx = cos(turn.x), sx = sin(turn.x);
	p = vec3(p.x * cy + p.z * sy, p.y, -p.x * sy + p.z * cy);
	p = vec3(p.x, p.y * cx - p.z * sx, p.y * sx + p.z * cx);
	float w = max(0.35, 1.0 + p.z / 1700.0);
	VERTEX = p.xy / w;
	where = vec3(uv, 1.0) / w;
}

void fragment() {
	vec2 uv = where.xy / where.z;
	vec4 folds = texture(crease, uv * vec2(1.0, 1.5) * 0.85 + seed * 0.37);
	vec2 slope = (folds.rg * 2.0 - 1.0) * (wrinkle + crumple * 1.6 + empty * 0.35);
	// Cards inside push the middle up. The seams at both ends stay flat.
	vec2 c = uv * 2.0 - 1.0;
	float body = smoothstep(0.0, 0.16, uv.y) * smoothstep(1.0, 0.84, uv.y);
	slope.x += sign(c.x) * pow(abs(c.x), 7.0) * 1.3 * body * (1.0 - empty * 0.8);
	slope.y += (smoothstep(0.13, 0.07, uv.y) * -0.7 + smoothstep(0.87, 0.93, uv.y) * 0.7) * body * 1.4;
	vec2 lamp = light * 0.9 + turn.yx * vec2(1.4, -1.4) + vec2(-0.25, -0.35);
	float rake = dot(slope, lamp);
	float gloss = pow(clamp(1.0 - length(slope - lamp * 0.62), 0.0, 1.0), 4.0);
	float streak = exp(-pow((dot(uv - 0.5, vec2(0.94, 0.34)) + slope.x * 0.20 - lamp.x * 0.62) / 0.085, 2.0));

	float cut = line_at(uv.x) + jag(uv.x);
	float soft = max(fwidth(uv.y), 0.0004);
	float open = step(torn.x, uv.x) * step(uv.x, torn.y);
	float above = clamp((cut - uv.y) / soft + 0.5, 0.0, 1.0);
	vec4 ink = texture(print_tex, uv);
	vec3 silver = vec3(0.60, 0.64, 0.70);
	vec3 color = ink.rgb;
	float alpha = 1.0;
	float raw = 0.0;
	if (part == 0) {
		alpha = 1.0 - open * above;
		raw = open * smoothstep(0.0085, 0.0015, uv.y - cut);
	} else if (part == 1) {
		alpha = above * open;
		raw = smoothstep(0.0085, 0.0015, cut - uv.y);
		if (curl_side < 0.0) {
			color = silver * (0.8 + 0.4 * folds.b);
			raw = 0.0;
		}
	} else {
		// The far wall of the open wrapper.
		cut -= 0.013 + jag(uv.x + 0.37) * 1.4;
		alpha = open * clamp((uv.y - cut) / soft + 0.5, 0.0, 1.0);
		color = silver * (0.50 + 0.35 * folds.b);
	}
	color = mix(color, vec3(0.93, 0.95, 0.98), raw * 0.85);
	color *= 0.92 + rake * 0.80;
	// Bright ink keeps its detail under the shine.
	float room = 1.0 - 0.72 * dot(color, vec3(0.30, 0.55, 0.15));
	color += (gloss * vec3(0.34, 0.36, 0.40) + streak * vec3(0.16, 0.17, 0.19)) * max(room, 0.12);
	if (part == 1) {
		color *= 0.80 + 0.35 * abs(curl_side);
	}
	vec2 rim = min(uv, 1.0 - uv) * pack_size;
	// Pinked ends, straight sides.
	float teeth = (abs(fract(uv.x * 34.0) - 0.5)) * 7.0;
	float edge = min(rim.x, rim.y - teeth * (1.0 - crumple));
	float px = max(fwidth(edge), 0.001);
	alpha *= clamp(edge / px, 0.0, 1.0);
	color *= mix(0.62, 1.0, smoothstep(0.0, 9.0, rim.x));
	COLOR = vec4(max(color, vec3(0.0)) * dim, alpha * COLOR.a);
}
