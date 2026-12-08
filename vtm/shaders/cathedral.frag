// Cathédrale infinie : fractale apollonienne (inversions sphériques répétées) qui remplit tout l'espace de
// voûtes, d'arches et de dômes ; la caméra vole à travers.
vec4 A, B;
vec4 orb;

vec2 axis;   // centre du couloir de vol : le repli symétrique se fait autour de lui (le couloir reste libre)

float de(vec3 p) {
    p = symFold(p - vec3(axis, 0.0), uSym3) + vec3(axis, 0.0);
    float s = 1.0 + 0.2 * A.x + 0.04 * sin(uMotion * 0.07);   // forme : bulles rondes ↔ dentelle
    float scale = 1.0;
    orb = vec4(1000.0);
    int it = 5 + int(4.0 * uDetail);
    for (int i = 0; i < 9; i++) {
        if (i >= it) break;
        p = -1.0 + 2.0 * fract(0.5 * p + 0.5);
        float r2 = dot(p, p);
        orb = min(orb, vec4(abs(p), r2));
        float k = s / r2;
        p *= k;
        scale *= k;
    }
    return 0.25 * abs(p.y) / scale;
}

void main() {
    A = shapeA(); B = shapeB();
    vec2 uv = centered();
    float t = camT() * (uCam == 0 ? 0.3 : 0.2);
    // Couloir libre de la fractale (y ≈ 1, x ≈ ±0,5) : la caméra y serpente sans traverser les parois
    axis = vec2(B.w > 0.5 ? 0.5 : -0.5, 1.0);
    vec3 ro = vec3(axis.x + 0.07 * sin(t * 1.3 + B.x * 6.0), 1.0 + 0.07 * cos(t * 1.1), t);
    if (uCam == 4) ro += 0.003 * vec3(sin(t * 90.0), cos(t * 70.0), 0.0) * (0.4 + uBeat);
    vec3 rd = lookAt(ro, ro + vec3(0.3 * sin(t * 0.7), 0.2 * cos(t * 0.5), 1.0), uv, 1.3);
    rd.xy = rot(uCam == 2 ? t * 1.2 : 0.15 * sin(t * 0.9)) * rd.xy;

    float tt = 0.0;
    int steps = 0, maxSteps = 140 + int(60.0 * uDetail);
    bool hit = false;
    for (int i = 0; i < 200; i++) {
        if (i >= maxSteps) break;
        float d = de(ro + rd * tt);
        if (d < 0.0002 * (1.0 + 4.0 * tt)) { hit = true; break; }
        tt += d;
        steps = i;
        if (tt > 12.0) break;
    }

    vec3 col = uPal[3] * 0.6 + pal(0.3 + uMotion * 0.02) * pow(float(steps) / float(maxSteps), 2.0) * 0.4;  // halo
    if (hit) {
        vec3 p = ro + rd * tt;
        vec4 o = orb;
        vec2 e = vec2(0.0005 * (1.0 + 4.0 * tt), 0.0);
        vec3 n = normalize(vec3(de(p + e.xyy) - de(p - e.xyy), de(p + e.yxy) - de(p - e.yxy), de(p + e.yyx) - de(p - e.yyx)));
        float ao = 1.0 - float(steps) / float(maxSteps);                 // les recoins sont plus sombres
        float diff = 0.5 + 0.5 * dot(n, normalize(vec3(0.4, 0.7, -0.6)));  // éclairage doux enveloppant
        col = mix(pal(log(o.w + 1e-4) * (0.4 + 0.5 * B.y) + o.x + B.z + uMotion * 0.02), hueShift(pal(o.z + B.w), TAU * (0.25 + 0.5 * B.x) + dot(n, vec3(0.4, 0.7, 0.3)) * 2.0 + p.z * 0.3), 0.5);
        col *= (0.45 + 1.0 * diff) * (0.55 + 0.45 * ao);
        col += pal(o.y + 0.5) * pow(1.0 - abs(dot(n, rd)), 4.0) * (0.25 + 0.8 * uBeat);   // liserés
    }
    col = mix(col, mix(uPal[3], pal(tt * 0.1 + 0.5), 0.4) * 0.8, 1.0 - exp(-tt * 0.1));
    fragColor = vec4(col, 1.0);
}
