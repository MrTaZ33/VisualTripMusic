// Mandelbulb en raymarching : la puissance « respire » avec les basses, caméra en orbite lente.
float power;

float de(vec3 p, out float trap) {
    vec3 z = p;
    float dr = 1.0, r = 0.0;
    trap = 1e9;
    for (int i = 0; i < 8; i++) {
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
    power = 6.0 + 3.0 * uParams.x + 1.2 * sin(uMotion * 0.12) + 0.8 * uBass;
    vec2 uv = centered();

    float ang = uMotion * 0.07 + uParams.y * TAU;
    float dist = 2.6 - 0.25 * uBass;
    vec3 ro = dist * vec3(cos(ang), 0.45 * sin(uMotion * 0.05), sin(ang));
    vec3 fw = normalize(-ro), rt = normalize(cross(vec3(0, 1, 0), fw)), up = cross(fw, rt);
    vec3 rd = normalize(fw * 1.6 + uv.x * rt + uv.y * up);

    float t = 0.0, trap = 0.0;
    int steps = 0;
    bool hit = false;
    for (int i = 0; i < 110; i++) {
        float d = de(ro + rd * t, trap);
        if (d < 0.0008 * t) { hit = true; break; }
        t += d;
        steps = i;
        if (t > 6.0) break;
    }

    float glow = float(steps) / 110.0;
    vec3 col = pal(length(uv) * 0.3 + uMotion * 0.03) * 0.15 + pal(0.6 + uMotion * 0.04) * glow * glow * 1.2;
    if (hit) {
        vec3 p = ro + rd * t;
        float tr;
        vec2 e = vec2(0.0008, 0.0);
        vec3 n = normalize(vec3(de(p + e.xyy, tr) - de(p - e.xyy, tr),
                                de(p + e.yxy, tr) - de(p - e.yxy, tr),
                                de(p + e.yyx, tr) - de(p - e.yyx, tr)));
        float diff = max(dot(n, normalize(vec3(0.6, 0.8, -0.4))), 0.0);
        float ao = 1.0 - glow;
        col = pal(trap * 1.4 + uMotion * 0.05 + uParams.z) * (0.25 + 0.9 * diff) * ao;
        col += pal(trap + 0.5) * pow(1.0 - abs(dot(n, rd)), 3.0) * (0.4 + uBeat); // liseré sur le beat
    }
    col *= 0.85 + 0.4 * uBeat;
    fragColor = vec4(col, 1.0);
}
