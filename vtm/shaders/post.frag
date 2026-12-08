// Passe finale : transition A→B (4 styles), kaléidoscope en surimpression, aberration, lueur, traînées,
// courbe de contraste, grain, mode safe. Tous les dosages viennent de l'ADN.
uniform sampler2D texA, texB, texPrev;
uniform float uMix;      // progression de la transition [0,1]
uniform int uStyle;      // 0 dissolution, 1 plongeon, 2 tourbillon, 3 coupe
uniform int uSafe;
uniform float uTrails, uAberr, uGlow, uGrain, uKaleido, uContrast;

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
    vec2 off = (uv - 0.5) * (0.001 + uAberr * (0.006 + 0.01 * uHigh + 0.008 * uBeat));
    vec3 col = vec3(sceneAt(uv + off).r, sceneAt(uv).g, sceneAt(uv - off).b);

    if (uKaleido > 0.0) {
        vec2 asp = vec2(uRes.x / uRes.y, 1.0), c = (uv - 0.5) * asp;
        float s = TAU / 6.0, an = abs(mod(atan(c.y, c.x) + uMotion * 0.02, s) - 0.5 * s);
        col = mix(col, sceneAt(0.5 + length(c) * vec2(cos(an), sin(an)) / asp), 0.6 * uKaleido);
    }

    if (uGlow > 0.0) {
        float d = 0.008;
        vec3 g = sceneAt(uv + vec2(d, 0)) + sceneAt(uv - vec2(d, 0)) + sceneAt(uv + vec2(0, d)) + sceneAt(uv - vec2(0, d));
        col += max(g * 0.25 - 0.45, 0.0) * uGlow * 1.5;
    }

    // Traînées dosées : seules les zones lumineuses de l'image précédente persistent
    vec2 puv = 0.5 + rot(0.003 * sin(uMotion * 0.2)) * (uv - 0.5) * (0.988 - 0.008 * uBass);
    col = max(col, texture(texPrev, puv).rgb * 0.93 * uTrails);

    // Contraste : courbe en S, noirs profonds, saturation légèrement poussée
    col = clamp(col, 0.0, 1.0);
    col = mix(col, smoothstep(0.0, 1.0, col), uContrast);
    float black = 0.07 * uContrast;
    col = max(col - black, 0.0) / (1.0 - black);
    col = pow(col, vec3(1.0 + 0.5 * uContrast));
    float l = dot(col, vec3(0.299, 0.587, 0.114));
    col = clamp(mix(vec3(l), col, 1.15), 0.0, 1.0);

    col += (hash(gl_FragCoord.xy + fract(uMotion * 7.3) * 100.0) - 0.5) * 0.12 * uGrain;

    if (uSafe == 1) {
        vec3 last = texture(texPrev, uv).rgb;
        col = last + clamp(col - last, -0.06, 0.06);
    }
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
