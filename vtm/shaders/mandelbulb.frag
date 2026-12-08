// Mandelbulb en raymarching : puissance tirée par la graine (2 → bulbe lisse, 10 → hérissé), qui respire
// avec les basses. Caméra : plongeon vers la surface, survol rasant, orbite ou dérive.
float power;

float de(vec3 p, out float trap) {
    p = symFold(p, uSym3);   // N lobes autour de l'axe
    vec3 z = p;
    float dr = 1.0, r = 0.0;
    trap = 1e9;
    int it = 6 + int(5.0 * uDetail);
    for (int i = 0; i < 11; i++) {
        if (i >= it) break;
        r = length(z);
        if (r > 2.0) break;
        float th = acos(clamp(z.z / r, -1.0, 1.0)) * power;
        float ph = atan(z.y, z.x) * power;
        dr = pow(r, power - 1.0) * power * dr + 1.0;
        z = pow(r, power) * vec3(sin(th) * cos(ph), sin(th) * sin(ph), cos(th)) + p;
        trap = min(trap, length(z));
    }
    return 0.5 * log(r) * r / dr;
}

void main() {
    vec4 A = shapeA(), B = shapeB();
    power = 2.0 + 8.0 * A.x + 0.8 * sin(uMotion * 0.1) + 0.6 * uBass;
    vec2 uv = centered();
    float t = camT();

    float ang = t * 0.06 + B.x * TAU, dist = 2.6, h = 0.45 * sin(t * 0.05);
    if (uCam == 0) dist = 1.3 + 1.4 * (0.5 + 0.5 * cos(t * 0.05));   // plongeon vers la surface
    else if (uCam == 1) { dist = 1.45; h = 0.6 * sin(t * 0.11); ang = t * 0.12; }  // survol rasant
    else if (uCam == 3) { ang = 0.6 * sin(t * 0.03) + B.x * TAU; }
    vec3 ro = dist * vec3(cos(ang), h, sin(ang));
    if (uCam == 4) ro += 0.02 * vec3(sin(t * 3.1), cos(t * 2.3), sin(t * 2.7)) * (0.4 + uBeat);
    vec3 rd = lookAt(ro, vec3(0.0), uv, 1.6);

    float tt = 0.0, trap = 0.0;
    int steps = 0, maxSteps = 110 + int(60.0 * uDetail);
    bool hit = false;
    for (int i = 0; i < 170; i++) {
        if (i >= maxSteps) break;
        float d = de(ro + rd * tt, trap);
        if (d < 0.0004 * tt) { hit = true; break; }
        tt += d;
        steps = i;
        if (tt > 6.0) break;
    }

    float glow = float(steps) / float(maxSteps);
    vec3 col = mix(uPal[3] * 0.7, pal(uv.y * 0.4 + 0.6 + uMotion * 0.03) * 0.6, 0.35 + 0.4 * glow * glow);
    if (hit) {
        vec3 p = ro + rd * tt;
        float tr;
        vec2 e = vec2(0.0006, 0.0);
        vec3 n = normalize(vec3(de(p + e.xyy, tr) - de(p - e.xyy, tr),
                                de(p + e.yxy, tr) - de(p - e.yxy, tr),
                                de(p + e.yyx, tr) - de(p - e.yyx, tr)));
        float diff = max(dot(n, normalize(vec3(0.6, 0.8, -0.4))), 0.0);
        // Couleur selon le piège d'orbite ET l'orientation de la surface : plusieurs teintes sur l'objet
        col = mix(pal(trap * (2.5 + 2.0 * B.y) + uMotion * 0.04 + B.z), hueShift(pal(trap * 1.5 + B.w), TAU * (0.25 + 0.5 * B.x) + dot(n, vec3(0.5, 0.6, 0.3)) * 2.0), 0.5);
        col *= (0.4 + 0.8 * diff) * (1.0 - 0.5 * glow);
        col += pal(trap + 0.5) * pow(1.0 - abs(dot(n, rd)), 3.0) * (0.3 + 0.8 * uBeat);
    }
    fragColor = vec4(col, 1.0);
}
