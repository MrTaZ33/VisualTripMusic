// Tunnel infini : profondeur = 1/r, on avance sur l'horloge musicale, des anneaux lumineux partent sur le beat.
void main() {
    vec2 p = centered();
    p += 0.08 * vec2(sin(uMotion * 0.37), cos(uMotion * 0.29)); // le centre dérive
    float r = length(p);
    float a = atan(p.y, p.x) / TAU;

    float depth = 0.35 / max(r, 1e-3) + uMotion * 0.9;
    float twist = a + 0.15 * sin(depth * 0.5 + uParams.x * TAU) + uMotion * 0.03;
    float N = 4.0 + floor(uParams.y * 8.0);

    float pattern = sin(twist * TAU * N) * sin(depth * TAU * 0.5);
    pattern = 0.5 + 0.5 * sign(pattern) * pow(abs(pattern), 0.4 - 0.25 * uBass);

    vec3 col = pal(depth * 0.08 + twist * 0.5 + uParams.z) * (0.35 + 0.65 * pattern);

    // Anneau émis au beat, qui s'éloigne pendant la phase du beat
    float ring = exp(-abs(fract(depth * 0.25 - uPhase) - 0.5) * 40.0);
    col += pal(depth * 0.08 + 0.5) * ring * uBeat * 1.5;

    col *= smoothstep(0.0, 0.25, r);       // fond du tunnel sombre
    col *= 0.8 + 0.4 * uEnergy;
    fragColor = vec4(col, 1.0);
}
