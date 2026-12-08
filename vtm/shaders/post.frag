// Passe finale : transition A→B (4 styles), courbe de contraste, mode safe. Pas d'effet superposé : l'image de la
// scène reste nette.
uniform sampler2D texA, texB, texPrev;
uniform float uMix;      // progression de la transition [0,1]
uniform int uStyle;      // 0 dissolution, 1 plongeon, 2 tourbillon, 3 coupe
uniform int uSafe;
uniform float uContrast;
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

vec3 sceneAt(vec2 uv) {
    if (uMix <= 0.0) return texture(texA, uv).rgb;
    vec2 c = uv - 0.5, asp = vec2(uRes.x / uRes.y, 1.0);
    if (uStyle == 1) {
        // Plongeon : on s'enfonce dans A pendant qu'un portail vers B s'ouvre au centre
        vec3 a = texture(texA, 0.5 + c / (1.0 + 4.0 * uMix * uMix)).rgb;
        vec3 b = texture(texB, 0.5 + c * (0.35 + 0.65 * uMix)).rgb;
        float r = length(c * asp), R = uMix * 1.1;
        return mix(a, b, smoothstep(R + 0.06, R - 0.06, r));
    }
    if (uStyle == 2) {
        // Tourbillon : l'image tourne de plus en plus fort au milieu de la transition
        float k = 1.0 - abs(2.0 * uMix - 1.0);
        vec2 s = 0.5 + rot(k * 4.0 * (1.0 - length(c * asp))) * c;
        return mix(texture(texA, s).rgb, texture(texB, s).rgb, smoothstep(0.3, 0.7, uMix));
    }
    if (uStyle == 3) return uMix < 0.5 ? texture(texA, uv).rgb : texture(texB, uv).rgb;
    float n = 0.6 * noise(uv * 5.0 + uMotion * 0.3) + 0.4 * noise(uv * 13.0 - uMotion * 0.2);
    return mix(texture(texA, uv).rgb, texture(texB, uv).rgb, smoothstep(n - 0.2, n + 0.2, uMix * 1.4 - 0.2));
}

void main() {
    vec2 uv = gl_FragCoord.xy / uRes;
    vec3 col = clamp(sceneAt(uv), 0.0, 1.0);

    // Contraste sans écraser les noirs : ombres relevées, courbe en S douce, saturation légèrement poussée
    col = pow(col, vec3(0.85));
    col = mix(col, smoothstep(0.0, 1.0, col), 0.7 * uContrast);
    float l = dot(col, vec3(0.299, 0.587, 0.114));
    col = clamp(mix(vec3(l), col, 1.15), 0.0, 1.0);

    if (uSafe == 1) {
        vec3 last = texture(texPrev, uv).rgb;
        col = last + clamp(col - last, -0.06, 0.06);
    }
    fragColor = vec4(col, 1.0);
}
