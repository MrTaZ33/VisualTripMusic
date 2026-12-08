// Travelling infini dans une éponge de Menger répétée : on file dans le couloir central (le grand trou de
// l'éponge), qui peut se tordre ; les galeries latérales défilent.
vec4 A, B;

float sdBox(vec3 p, vec3 b) { vec3 q = abs(p) - b; return length(max(q, 0.0)) + min(max(q.x, max(q.y, q.z)), 0.0); }

float de(vec3 p, out float trap) {
    p.xy = rot(p.z * 0.06 * (A.x - 0.5)) * p.xy;   // couloir qui se tord
    p = symFold(p, uSym3);                          // couloir kaléidoscopique à N faces
    p = mod(p + 1.0, 2.0) - 1.0;                   // répétition infinie
    float d = sdBox(p, vec3(1.0)), s = 1.0;
    trap = 1e9;
    int it = 4 + int(2.0 * uDetail);
    it = min(it, 5);
    for (int m = 0; m < 5; m++) {
        if (m >= it) break;
        vec3 a = mod(p * s, 2.0) - 1.0;
        s *= 3.0;
        vec3 r = abs(1.0 - 3.0 * abs(a));
        float c = (min(max(r.x, r.y), min(max(r.y, r.z), max(r.z, r.x))) - 1.0) / s;
        d = max(d, c);
        trap = min(trap, length(a));
    }
    return d;
}

void main() {
    A = shapeA(); B = shapeB();
    vec2 uv = centered();
    float t = camT() * (uCam == 0 ? 0.9 : 0.6);
    vec3 ro = vec3(0.12 * sin(t * 0.4), 0.12 * cos(t * 0.3), t);
    if (uCam == 4) ro.xy += 0.01 * vec2(sin(t * 9.0), cos(t * 7.0)) * (0.4 + uBeat);
    vec3 rd = lookAt(ro, ro + vec3(0.15 * sin(t * 0.2 + B.x * 6.0), 0.1 * cos(t * 0.17), 1.0), uv, 1.2);
    rd.xy = rot(t * 0.05 * (B.y - 0.5) + (uCam == 2 ? t * 0.1 : 0.0)) * rd.xy;   // roulis

    float tt = 0.0, trap = 0.0;
    int steps = 0, maxSteps = 110 + int(50.0 * uDetail);
    for (int i = 0; i < 160; i++) {
        if (i >= maxSteps) break;
        float d = de(ro + rd * tt, trap);
        if (d < 0.0005 * tt || tt > 20.0) break;
        tt += d;
        steps = i;
    }
    vec3 p = ro + rd * tt;
    float tr;
    vec2 e = vec2(0.001, 0.0);
    vec3 n = normalize(vec3(de(p + e.xyy, tr) - de(p - e.xyy, tr), de(p + e.yxy, tr) - de(p - e.yxy, tr),
                            de(p + e.yyx, tr) - de(p - e.yyx, tr)));
    float ao = 0.4 + 0.6 * (1.0 - float(steps) / float(maxSteps));
    float diff = max(dot(n, -rd), 0.0);
    vec3 col = mix(pal(trap * (2.5 + 2.0 * B.z) + p.z * 0.12 + uMotion * 0.02), hueShift(pal(trap * 1.5 + B.w), TAU * (0.25 + 0.5 * B.x) + dot(n, vec3(0.6, 0.3, 0.5)) * 2.0 + p.z * 0.2), 0.5);
    col *= (0.4 + 0.8 * diff) * ao;
    col += pal(p.z * 0.05 + 0.5) * exp(-trap * 6.0) * (0.3 + uBeat);             // arêtes lumineuses
    col = mix(col, mix(uPal[3], pal(p.z * 0.04 + 0.5), 0.4) * 0.8, 1.0 - exp(-tt * (0.1 - 0.05 * uEnergy)));  // brouillard coloré
    fragColor = vec4(col, 1.0);
}
