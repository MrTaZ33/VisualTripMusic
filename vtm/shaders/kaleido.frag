// Kaléidoscope : espace replié en N secteurs, puis fractale « kaliset » (p = |p|/p² − k) qui respire avec l'énergie.
void main() {
    vec2 p = centered();
    float N = 6.0 + floor(uParams.y * 6.0);
    float sec = TAU / N;
    float r = length(p), a = atan(p.y, p.x) + uMotion * 0.08;
    a = abs(mod(a, sec) - 0.5 * sec);
    p = r * vec2(cos(a), sin(a));
    p *= 1.6 + 0.3 * sin(uMotion * 0.15) - 0.25 * uBass;

    vec2 k = vec2(0.75 + 0.12 * sin(uMotion * 0.21 + uParams.x * TAU), 0.55 + 0.25 * uParams.z + 0.05 * uMid);
    // On accumule une teinte et une intensité séparément : moyenner des couleurs les délave en gris
    float hue = 0.0, w = 0.0;
    for (int i = 0; i < 10; i++) {
        p = abs(p) / dot(p, p) - k;
        float d = length(p);
        float g = exp(-d * (1.5 - 0.6 * uEnergy));
        hue += (float(i) * 0.08 + d * 0.15) * g;
        w += g;
    }
    vec3 col = pal(hue / max(w, 1e-3) * 3.0 + uMotion * 0.05) * clamp(w * 0.35, 0.0, 1.3);
    col *= 0.8 + 0.6 * uBeat;
    col *= smoothstep(1.4, 0.2, r); // vignette douce
    fragColor = vec4(col, 1.0);
}
