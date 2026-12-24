shader_type canvas_item;
render_mode blend_mix;
// A card with real depth. The setting, border, object and title are separate layers that
// slide against each other as the phone tilts, and the object is relit from its shape map.

uniform sampler2D backdrop : source_color, filter_linear_mipmap;
uniform sampler2D object_color : source_color, filter_linear_mipmap;
uniform sampler2D object_shape : filter_linear_mipmap;
uniform sampler2D title : source_color, filter_linear_mipmap;
uniform sampler2D frame : source_color, filter_linear_mipmap;
uniform sampler2D foil : filter_linear_mipmap, repeat_enable;
uniform sampler2D reverse : source_color, filter_linear_mipmap;
uniform sampler2D edition : source_color, filter_linear_mipmap;
uniform bool illustration = false;

uniform vec2 card_size = vec2(480.0, 672.0);
uniform vec2 turn = vec2(0.0);      // pitch and yaw, in radians
uniform vec2 tilt = vec2(0.0);      // where the light and the eye are, -1 to 1
uniform vec2 light_shift = vec2(0.0); // sliding under the light without changing parallax
uniform float curl = 0.0;           // bends the card away from the thumb
uniform int rarity = 0;             // See Catalog.Rarity for the printing order
uniform float dim = 1.0;            // 1 is fully lit
uniform float flash = 0.0;          // a glint running over the card
uniform float depth = 1.0;          // how much the layers move

varying vec3 where;                 // uv and 1/w, for true perspective
varying float side;

const float PAD = 0.012;
const vec2 SHAPE = vec2(750.0, 1050.0);

void vertex() {
	vec2 uv = UV * (1.0 + 2.0 * PAD) - PAD;
	vec3 p = vec3((uv - 0.5) * card_size, 0.0);
	float bend = uv.x - 0.5;
	p.z += curl * (bend * bend * card_size.x * 1.4 + (uv.y - 0.5) * bend * card_size.x * 0.7);
	float cy = cos(turn.y), sy = sin(turn.y), cx = cos(turn.x), sx = sin(turn.x);
	p = vec3(p.x * cy + p.z * sy, p.y, -p.x * sy + p.z * cy);
	p = vec3(p.x, p.y * cx - p.z * sx, p.y * sx + p.z * cx);
	float w = 1.0 + p.z / 1700.0;
	VERTEX = p.xy / w;
	where = vec3(uv, 1.0) / w;
	side = cy * cx;
}

float rounded(vec2 p, vec2 half_size, float r) {
	vec2 q = abs(p) - half_size + r;
	return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r;
}

vec3 rainbow(float phase) {
	return 0.5 + 0.5 * cos(6.28318 * (phase + vec3(0.0, 0.33, 0.67)));
}

// A signed distance can be negative. pow(x, 2.0) is undefined there on GLES.
float highlight(float distance_to_light) {
	return exp(-distance_to_light * distance_to_light);
}

vec4 inside(sampler2D picture, vec2 uv, float lod) {
	vec4 c = textureLod(picture, uv, lod);
	vec2 edge = step(vec2(0.0), uv) * step(uv, vec2(1.0));
	return vec4(c.rgb, c.a * edge.x * edge.y);
}

void fragment() {
	vec2 uv = where.xy / where.z;
	vec2 at = (uv - 0.5) * SHAPE;
	float outer = rounded(at, SHAPE * 0.5, 34.0);
	float soft = max(fwidth(outer), 0.0001);
	float mask = clamp(0.5 - outer / soft, 0.0, 1.0);
	vec3 color;
	if (side < 0.0) {
		color = texture(reverse, vec2(1.0 - uv.x, uv.y)).rgb;
		float sheen = highlight((uv.x * 0.7 + uv.y * 0.5 - 0.6 - tilt.x * 0.5) / 0.16);
		color += sheen * 0.07 + flash * 0.3;
	} else {
		vec2 eye = tilt * depth;
		bool full = rarity == 3;
		bool foiled = rarity >= 2;
		// The window in the border. Nothing behind it shows outside it.
		float hole = rounded(at, SHAPE * 0.5 - (full ? 0.0 : 25.0), full ? 34.0 : 20.0);
		float window = clamp(0.5 - hole / soft, 0.0, 1.0);

		vec2 far = 0.5 + (uv - 0.5) * vec2(0.8333, 0.8333) + eye * vec2(0.062, 0.045);
		if (illustration) {
			// A square painting under a separate floating nameplate.
			far = 0.5 + (uv - vec2(0.5, 0.38)) * vec2(0.986, 1.38) + eye * 0.012;
		}
		color = texture(backdrop, far).rgb;
		if (rarity == 5) {
			// The magenta plate slipped in the press.
			color.g = texture(backdrop, far + vec2(0.024, -0.009)).g;
		}
		if (illustration) {
			color *= 1.0 - 0.94 * smoothstep(0.60, 0.745, uv.y);
		}

		// Two reflected strip lights. The local slope follows the bend in vertex().
		vec2 p = uv - 0.5;
		vec2 angle = tilt + light_shift + curl * vec2(2.8 * p.x + 0.7 * p.y, 0.5 * p.x);
		float sweep = dot(p, vec2(0.80, 0.60)) - dot(angle, vec2(0.55, 0.35));
		float band = highlight(sweep / 0.19);
		float band2 = highlight((sweep + 0.62) / 0.13) * 0.7;
		vec3 spectrum = vec3(0.0);
		vec3 shine = vec3(0.0);
		if (foiled) {
			// The foil map stores groove directions and sparkle density. The light
			// travels over those fixed grooves, changing their hue and brightness.
			vec3 pattern = texture(foil, uv * vec2(1.0, 1.4) * 1.15).rgb;
			vec2 facet = pattern.rg * 2.0 - 1.0;
			vec2 ray = angle - p * vec2(0.68, 0.95);
			float incidence = dot(ray, facet);
			float phase = 0.24 + 0.85 * incidence - 1.45 * sweep + 0.38 * ray.y;
			if (rarity == 4) {
				spectrum = mix(vec3(1.0, 0.58, 0.12), vec3(1.0, 0.96, 0.76), 0.5 + 0.5 * sin(phase * 6.28318));
			} else if (rarity == 7) {
				spectrum = mix(vec3(0.70, 0.3, 1.0), vec3(1.0, 0.91, 0.65), 0.5 + 0.5 * cos(phase * 6.28318));
			} else {
				spectrum = rainbow(phase);
			}
			float reflection = highlight((incidence - 0.18) / 0.24);
			float glint = highlight((incidence + 0.18 * sweep - 0.12) / 0.085);
			float glitter = pattern.b * pattern.b * glint;
			shine = spectrum * ((band + band2) * (0.30 + 0.60 * reflection) + 0.17 * reflection);
			shine += (spectrum + vec3(0.55)) * glitter;
			if (rarity == 6) {
				// Cross-cut diamonds diffract the light in alternating directions.
				vec2 lattice = vec2(at.x + at.y, at.x - at.y) / 86.0;
				vec2 tile = floor(lattice);
				vec2 cut = abs(fract(lattice) - 0.5);
				float ridge = smoothstep(0.455, 0.5, max(cut.x, cut.y));
				float facet_phase = dot(tile, vec2(0.09, 0.15)) + sweep + 0.07 * incidence;
				spectrum = rainbow(facet_phase);
				shine = 0.35 * shine + spectrum * (0.44 + 0.60 * band + 0.54 * ridge);
			}
		}

		// The object, nearer parts moving more than far ones.
		vec4 thing = vec4(0.0);
		vec3 shape = vec3(0.5);
		float shade = 0.0;
		if (!illustration) {
			vec2 spot = uv;
			for (int i = 0; i < 4; i++) {
				float near = textureLod(object_shape, spot, 4.6).b;
				spot = uv - eye * vec2(0.080, 0.056) * (near - 0.38);
			}
			thing = inside(object_color, spot, 0.0);
			if (rarity == 5) {
				thing.g = inside(object_color, spot + vec2(0.024, -0.009), 0.0).g;
			}
			shape = textureLod(object_shape, spot, 1.2).rgb;
			shade = textureLod(object_color, uv - eye * vec2(0.03, 0.02) + vec2(0.012, -0.012), 5.0).a;
		}
		if (foiled) {
			float strength = full ? 0.52 : (rarity == 4 ? 0.62 : 0.66);
			if (illustration) {
				strength *= rarity == 6 ? 0.70 : 0.48;
			}
			color = color * (1.0 - 0.10 * float(rarity == 2)) + shine * strength * (1.0 - 0.75 * smoothstep(0.45, 1.05, uv.y));
		}
		color *= 1.0 - shade * 0.42;

		vec4 rim = texture(frame, uv);
		vec3 metal = rim.rgb;
		if (rarity == 5) {
			metal = mix(vec3(0.10, 0.92, 0.93), vec3(1.0, 0.16, 0.46), step(at.x, 0.0)) * (0.55 + 0.5 * metal.g);
		} else if (rarity >= 6) {
			metal = (metal * 0.55 + spectrum * 0.65) * (0.78 + band * 0.42);
		} else if (rarity == 2 || rarity == 4) {
			metal *= (rarity == 2 ? 0.60 : 0.80) + (band + band2) * 0.50;
			metal += spectrum * (0.10 + (band + band2) * 0.42) * (rarity == 2 ? 0.80 : 0.45);
		} else {
			metal += (band + band2) * 0.10 * rim.a;
		}
		color = mix(color * window, metal, rim.a);

		// Better cards are too big for their border.
		float room = rarity >= 2 ? 1.0 : window;
		if (rarity >= 2 && !full) {
			room = max(window, step(at.y, -SHAPE.y * 0.5 + 60.0));
		}
		vec2 slope = shape.rg * 2.0 - 1.0;
		vec2 light = eye * 0.95 + vec2(-0.10, 0.14);
		float facing = sqrt(max(0.0, 1.0 - dot(slope, slope)));
		float rake = dot(slope, vec2(light.x, -light.y));
		float gloss = pow(clamp(1.0 - length(slope - vec2(light.x, -light.y) * 0.75), 0.0, 1.0), 5.0);
		vec3 body = thing.rgb * (1.0 + max(rake, -0.55) * 0.55) + gloss * 0.20;
		body += pow(1.0 - facing, 2.5) * max(0.0, rake) * 0.35;
		if (foiled) {
			// A little reflected color on the ink, strongest at the relief edges.
			body += shine * (0.09 + 0.18 * (1.0 - facing)) * (rarity == 2 ? 0.7 : 1.0);
		}
		color = mix(color, body, thing.a * room);

		// The title floats just above everything.
		vec2 above = vec2(uv.x, (uv.y - 0.6) / 0.4) - eye * vec2(0.012, 0.020);
		vec4 words = inside(title, above, 0.0);
		float plate = full ? 1.0 : mix(window, 1.0, step(0.9, dot(words.rgb, vec3(0.34))));
		color = mix(color, words.rgb, words.a * min(plate, 1.0));
		if (foiled) {
			color += spectrum * (band + band2) * 0.20 * smoothstep(0.55, 0.9, words.a) * step(0.35, words.g) * plate;
		}
		if (rarity >= 5) {
			vec4 stamp = inside(edition, (uv - vec2(0.043, 0.038)) * vec2(2.5, 14.0), 0.0);
			color = mix(color, stamp.rgb + spectrum * band * 0.18, stamp.a);
		}
		// Gloss over the whole card.
		color += (band * 0.075 + band2 * 0.05) * (rarity == 0 ? 0.7 : 1.0);
		color += flash * highlight((dot(p, vec2(0.8, 0.6)) - 1.4 + flash * 2.4) / 0.16) * vec3(0.62);
	}
	// A cut paper edge.
	color = mix(color, color * 1.25 + 0.05, smoothstep(-3.5, -1.0, outer) * 0.5);
	COLOR = vec4(color * dim, mask * COLOR.a);
}
