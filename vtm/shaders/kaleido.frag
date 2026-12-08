// Kaléidoscope : espace replié en N secteurs (symétrie), puis fractale « kaliset » (p = |p|/p² − k).
// k et l'échelle couvrent de larges plages → formes très différentes d'un tirage à l'autre. Contours lumineux.
void main() {
    vec4 A = shapeA(), B = shapeB();
    vec2 p = cam2d(centered(), 1.0);
    float N = max(uSym, 3.0), sec = TAU / N;
    float r = length(p), a = abs(mod(atan(p.y, p.x), sec) - 0.5 * sec);
    p = r * vec2(cos(a), sin(a)) * (1.0 + 1.4 * A.x - 0.25 * uBass);

    vec2 k = vec2(0.3 + 0.9 * A.y, 0.3 + 0.9 * A.z) + 0.04 * vec2(sin(uMotion * 0.2), cos(uMotion * 0.17));
    float iters = 6.0 + 8.0 * uDetail;
    float hue = 0.0, w = 0.0, minD = 1e9;
    for (int i = 0; i < 14; i++) {
        if (float(i) >= iters) break;
        p = abs(p) / dot(p, p) - k;
        float d = length(p);
        minD = min(minD, d);
        float g = exp(-d * (1.0 + 2.0 * B.x));
        hue += (float(i) * 0.08 + d * 0.15) * g;
        w += g;
    }
    vec3 col = pal(hue / max(w, 1e-3) * (2.0 + 3.0 * B.y) + uMotion * 0.04);
    float lines = exp(-minD * (20.0 + 30.0 * B.z));  // contours fins
    col *= 0.3 + clamp(w * 0.3, 0.0, 1.2) * (0.35 + 0.9 * lines);
    col *= (0.85 + 0.6 * uBeat) * mix(0.5, 1.0, smoothstep(1.5, 0.3, r));
    fragColor = vec4(col, 1.0);
}
