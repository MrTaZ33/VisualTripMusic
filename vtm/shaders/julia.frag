// Julia qui se déforme en continu : c orbite sur l'horloge musicale, les basses zooment, le beat secoue c.
void main() {
    vec2 p = centered() * (1.7 - 0.35 * uBass);
    p = rot(uMotion * 0.04) * p;

    float a = uMotion * 0.12 + uParams.x * TAU;
    vec2 c = (0.7885 + 0.02 * sin(uMotion * 0.31)) * vec2(cos(a), sin(a));
    c += 0.025 * uBeat * vec2(cos(a * 3.0), sin(a * 2.0));

    vec2 z = p;
    float n = 0.0, trap = 1e9;
    const float MAXI = 220.0;
    for (float i = 0.0; i < MAXI; i++) {
        z = vec2(z.x * z.x - z.y * z.y, 2.0 * z.x * z.y) + c;
        trap = min(trap, abs(z.x * z.y));
        if (dot(z, z) > 256.0) break;
        n++;
    }

    vec3 col;
    if (n >= MAXI) {
        // Intérieur : couleurs sombres qui ondulent avec les orbites piégées
        col = pal(trap * 2.0 + uMotion * 0.05) * 0.35;
    } else {
        float sn = n - log2(log2(dot(z, z))) + 4.0;
        col = pal(log(sn) * 0.9 + uMotion * 0.06 + uParams.y);
        col *= 0.6 + 0.4 * sin(sn * 0.6 - uMotion * 2.0);
        col *= clamp(sn / 25.0, 0.08, 1.0); // loin de l'ensemble = sombre, près du bord = lumineux
    }
    col *= 0.85 + 0.5 * uBeat + 0.3 * uEnergy;
    fragColor = vec4(col, 1.0);
}
