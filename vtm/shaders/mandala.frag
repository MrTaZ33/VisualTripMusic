// Géométrie sacrée : rosaces concentriques en traits lumineux (pétales = symétrie) qui tournent en sens
// alternés, sur une fleur de vie (réseau hexagonal de cercles) en fond.
float lineGlow(float d, float w) { return 1.0 - smoothstep(w, w + fwidth(d), abs(d)); }  // trait net, anticrénelé

void main() {
    vec4 A = shapeA(), B = shapeB();
    vec2 p = cam2d(centered(), 1.1);
    float r = length(p), a = atan(p.y, p.x);
    float N = max(uSym, 5.0);
    float w = 0.003 + 0.002 * uBeat;
    vec3 col = uPal[3] * 0.6 + pal(r * 0.3 + B.y) * 0.12;

    // Fleur de vie : distance au cercle le plus proche du réseau hexagonal
    if (B.z > 0.35) {
        float R = 0.12 + 0.1 * A.w;
        vec2 q = rot(uMotion * 0.01) * p;
        vec2 b1 = vec2(R, 0.0), b2 = vec2(0.5 * R, 0.866 * R);
        float j = floor(q.y / b2.y), i = floor((q.x - j * b2.x) / R);
        float dmin = 1e9;
        for (int dj = -1; dj <= 2; dj++)
            for (int di = -1; di <= 2; di++) {
                vec2 c = (i + float(di)) * b1 + (j + float(dj)) * b2;
                dmin = min(dmin, abs(length(q - c) - R));
            }
        col += pal(r * 0.5 + B.y + 0.5) * lineGlow(dmin, w) * 0.35;
    }

    // Rosaces : 5 anneaux de pétales
    for (int L = 0; L < 5; L++) {
        float fl = float(L);
        float R = (0.1 + 0.17 * fl * (0.8 + 0.4 * A.x)) * (1.0 + 0.06 * uBass);
        float aa = a + uMotion * 0.04 * (0.4 + B.x) * (mod(fl, 2.0) * 2.0 - 1.0);
        float n = N * (1.0 + fl * step(0.5, A.y));
        float sec = TAU / n, la = mod(aa, sec) - 0.5 * sec;
        vec2 q = r * vec2(cos(la), sin(la)) - vec2(R, 0.0);
        float pr = R * sin(0.5 * sec) * (0.9 + 0.7 * A.z);
        float g = lineGlow(length(q) - pr, w) + 0.6 * lineGlow(r - R, w);
        col += pal(fl * 0.2 + B.y + uMotion * 0.02) * g;
    }
    col *= (0.85 + 0.5 * uBeat) * mix(0.5, 1.0, smoothstep(1.4, 0.4, r));
    fragColor = vec4(col, 1.0);
}
