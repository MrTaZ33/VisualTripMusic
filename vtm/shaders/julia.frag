// Julia : c tiré n'importe où sur le bord de l'ensemble de Mandelbrot (cardioïde ou bulbe) → chaque tirage
// donne une famille de formes différente (spirales, dendrites, poussières). Fond sombre, contours nets.
void main() {
    vec4 A = shapeA(), B = shapeB();
    vec2 p = cam2d(centered(), 1.6 - 0.3 * uBass);
    if (B.x > 0.6 && uSym >= 3.0) {  // parfois repliée en kaléidoscope
        float s = TAU / uSym, a = abs(mod(atan(p.y, p.x), s) - 0.5 * s);
        p = length(p) * vec2(cos(a), sin(a));
    }

    float th = A.x * TAU;
    vec2 e = vec2(cos(th), sin(th));
    vec2 cardioid = 0.5 * e - 0.25 * vec2(cos(2.0 * th), sin(2.0 * th));
    vec2 bulb = vec2(-1.0, 0.0) + 0.25 * e;
    vec2 c = mix(cardioid, bulb, step(0.7, A.y)) * (1.0 + 0.05 * (A.z - 0.3));
    c += 0.015 * uBeat * e;

    float maxi = 80.0 + 220.0 * uDetail;
    vec2 z = p;
    float n = 0.0, trap = 1e9;
    for (int i = 0; i < 300; i++) {
        if (float(i) >= maxi) break;
        z = vec2(z.x * z.x - z.y * z.y, 2.0 * z.x * z.y) + c;
        trap = min(trap, abs(length(z) - 0.5 - 0.5 * B.y));
        if (dot(z, z) > 256.0) break;
        n++;
    }

    vec3 col;
    if (n >= maxi) {
        col = mix(uPal[3], pal(trap * 3.0 + B.z), 0.35) * 0.6;
    } else {
        float sn = n - log2(log2(dot(z, z))) + 4.0;
        col = pal(log(sn) * (0.5 + B.w) + uMotion * 0.03 + B.z);
        col *= smoothstep(1.5, 14.0, sn);                        // loin = noir, près du bord = lumineux
        col *= 0.75 + 0.25 * cos(sn * (0.3 + A.w) - uMotion);   // bandes lisibles
    }
    col *= 0.85 + 0.6 * uBeat;
    fragColor = vec4(col, 1.0);
}
