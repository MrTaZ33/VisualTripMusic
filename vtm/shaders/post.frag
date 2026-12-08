// Passe finale : transition A→B (dissolution par bruit), feedback/traînées, aberration chromatique, mode safe.
uniform sampler2D texA, texB, texPrev;
uniform float uMix;   // progression de la transition [0,1]
uniform int uSafe;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

vec3 scene(vec2 uv) {
    vec3 a = texture(texA, uv).rgb;
    if (uMix <= 0.0) return a;
    vec3 b = texture(texB, uv).rgb;
    float n = 0.6 * noise(uv * 5.0 + uMotion * 0.3) + 0.4 * noise(uv * 13.0 - uMotion * 0.2);
    float m = smoothstep(n - 0.2, n + 0.2, uMix * 1.4 - 0.2);
    return mix(a, b, m);
}

void main() {
    vec2 uv = gl_FragCoord.xy / uRes;
    vec2 off = (uv - 0.5) * (0.002 + 0.012 * uHigh + 0.006 * uBeat);
    vec3 col = vec3(scene(uv + off).r, scene(uv).g, scene(uv - off).b);

    // Traînées : l'image précédente, légèrement zoomée et tournée, persiste derrière
    vec2 puv = 0.5 + rot(0.004 * sin(uMotion * 0.2)) * (uv - 0.5) * (0.985 - 0.01 * uBass);
    vec3 prev = texture(texPrev, puv).rgb;
    col = max(col, prev * (0.72 + 0.15 * uEnergy));

    // Toujours très saturé
    float l = dot(col, vec3(0.299, 0.587, 0.114));
    col = clamp(mix(vec3(l), col, 1.3), 0.0, 1.0);

    if (uSafe == 1) {
        // Variation de luminosité bornée par frame : pas de flash brutal
        vec3 last = texture(texPrev, uv).rgb;
        col = last + clamp(col - last, -0.06, 0.06);
    }
    fragColor = vec4(col, 1.0);
}
