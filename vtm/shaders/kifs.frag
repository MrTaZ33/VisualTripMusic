// Système de fractales 3D (IFS kaléidoscopiques) : la graine choisit une famille et ses réglages.
//   0 tétraédrique (Sierpinski, pointes)   1 octaédrique (cristaux, croix)
//   2 icosaédrique (rosaces, symétrie 5)   3 mandelbox (architecture, cavités)
// Caméra « scale » (5) : zoom infini sans couture vers un sommet (le sommet est un point fixe de la fractale :
// à chaque facteur d'échelle, l'image redevient identique) → infiniment petit ou, à rebours, infiniment grand.
vec4 A, B;
int fam;
float S;           // facteur d'échelle de l'IFS
vec3 V;            // sommet / point fixe
float rx, ry;      // rotations entre les plis (0 en mode échelle, sinon l'auto-similarité est perdue)
vec4 trap;

const float PHI = 1.61803399;

float deKifs(vec3 p) {
    trap = vec4(1e9);
    if (fam == 3) {  // mandelbox : box fold + sphere fold
        vec4 q = vec4(p, 1.0), c = q;
        int it = 9 + int(5.0 * uDetail);
        for (int i = 0; i < 14; i++) {
            if (i >= it) break;
            q.xyz = clamp(q.xyz, -1.0, 1.0) * 2.0 - q.xyz;
            float r2 = dot(q.xyz, q.xyz);
            q *= clamp(max(0.25 / r2, 0.25), 0.0, 1.0);
            q = q * vec4(vec3(S), abs(S)) / 0.25 + c;
            trap = min(trap, vec4(abs(q.xyz), r2));
        }
        return (length(q.xyz) - abs(S - 1.0)) / q.w - pow(abs(S), float(1 - it));
    }
    vec3 n1 = normalize(vec3(-PHI, PHI - 1.0, 1.0)), n2 = normalize(vec3(PHI - 1.0, 1.0, -PHI));
    int it = 8 + int(5.0 * uDetail);
    float k = 1.0;
    for (int i = 0; i < 13; i++) {
        if (i >= it) break;
        if (fam == 0) {
            if (p.x + p.y < 0.0) p.xy = -p.yx;
            if (p.x + p.z < 0.0) p.xz = -p.zx;
            if (p.y + p.z < 0.0) p.zy = -p.yz;
        } else if (fam == 1) {
            p = abs(p);
            if (p.x < p.y) p.xy = p.yx;
            if (p.x < p.z) p.xz = p.zx;
            if (p.y < p.z) p.yz = p.zy;
        } else {
            p = abs(p);
            p -= 2.0 * min(0.0, dot(p, n1)) * n1;
            p -= 2.0 * min(0.0, dot(p, n2)) * n2;
            p -= 2.0 * min(0.0, dot(p, n1)) * n1;
        }
        p.xy = rot(rx) * p.xy;
        p.yz = rot(ry) * p.yz;
        p = p * S - V * (S - 1.0);
        k *= S;
        trap = min(trap, vec4(abs(p), dot(p, p)));
    }
    // Base pleine (sphère ou cube) : la fractale reste un volume, pas de la poussière
    float base = fam == 1 ? max(abs(p.x), max(abs(p.y), abs(p.z))) - 1.0 : length(p) - 1.2;
    return base / k;
}

float zs;          // échelle courante du zoom infini (1 hors mode échelle)
float de(vec3 p) {
    vec3 q = p;
    if (uCam == 1 && fam != 3) q = mod(q + 3.0, 6.0) - 3.0;   // travelling : champ infini de fractales
    if (uCam != 5) q = symFold(q, uSym3);
    return deKifs(V + (q - V) / zs) * zs;
}

void main() {
    A = shapeA(); B = shapeB();
    fam = int(uShape.x * 4.0);                 // famille figée par section (pas d'évolution)
    bool scaleCam = uCam == 5 && fam < 2;      // zoom infini exact : familles tétra / octa
    S = fam == 3 ? (uShape.y > 0.5 ? 2.0 + 0.8 * A.y : -1.5 - A.y) : (fam == 0 ? 2.0 : 2.4 + 0.8 * A.y);
    V = fam == 2 ? normalize(vec3(1.0, PHI, 0.0)) * 1.2 : vec3(1.0);
    rx = scaleCam ? 0.0 : (B.x - 0.5) * 0.45 + 0.05 * sin(uMotion * 0.05);
    ry = scaleCam ? 0.0 : (B.y - 0.5) * 0.45;
    zs = 1.0;

    vec2 uv = centered();
    float t = camT();
    float R = fam == 3 ? 2.0 * (abs(S) + 1.0) / (abs(S) - 1.0) : 2.2;   // taille de l'objet
    vec3 ro, target = vec3(0.0);
    if (scaleCam) {
        float u = t * 0.25 * (B.w > 0.5 ? 1.0 : -1.0);  // >0 : on plonge (infiniment petit), <0 : on recule
        zs = pow(abs(S), fract(u));
        vec3 ax = normalize(V), side = normalize(cross(ax, vec3(0.0, 1.0, 0.3)));
        side = side * cos(t * 0.1) + cross(ax, side) * sin(t * 0.1);     // lente rotation autour de l'axe
        ro = V + ax * 0.55 + side * 0.35;
        target = V;
    } else if (uCam == 1 && fam != 3) {  // travelling entre deux colonnes de fractales
        ro = vec3(3.0 + 0.7 * sin(t * 0.3), 0.7 * cos(t * 0.23), t * 2.0);
        target = ro + vec3(0.3 * sin(t * 0.2), 0.2 * cos(t * 0.17), 1.0);
    } else {                 // orbite, plongeon (approche), dérive, caméra portée
        float ang = t * 0.08 + B.z * TAU, dist = R * 1.5;
        if (uCam == 0 || uCam == 5) dist = R * (0.9 + 0.7 * (0.5 + 0.5 * cos(t * 0.07)));
        if (uCam == 3) ang = 0.7 * sin(t * 0.04) + B.z * TAU;
        ro = dist * vec3(cos(ang), 0.35 * sin(t * 0.05), sin(ang));
        if (uCam == 4) ro += 0.02 * R * vec3(sin(t * 3.1), cos(t * 2.3), sin(t * 2.7)) * (0.4 + uBeat);
    }
    vec3 rd = lookAt(ro, target, uv, 1.5);

    float tt = 0.0, far = scaleCam ? 4.0 : (uCam == 1 ? 30.0 : 3.0 * R);
    int steps = 0, maxSteps = 130 + int(60.0 * uDetail);
    bool hit = false;
    for (int i = 0; i < 190; i++) {
        if (i >= maxSteps) break;
        float d = de(ro + rd * tt);
        if (d < 0.0004 * (1.0 + tt)) { hit = true; break; }
        tt += d * 0.9;
        steps = i;
        if (tt > far) break;
    }

    vec3 col = mix(uPal[3] * 0.7, pal(uv.y * 0.3 + 0.2) * 0.6, 0.3 + 0.4 * pow(float(steps) / float(maxSteps), 2.0));
    if (hit) {
        vec3 p = ro + rd * tt;
        de(p);
        vec4 o = trap;
        vec2 e = vec2(0.0004 * (1.0 + tt), 0.0);
        vec3 n = normalize(vec3(de(p + e.xyy) - de(p - e.xyy), de(p + e.yxy) - de(p - e.yxy), de(p + e.yyx) - de(p - e.yyx)));
        float ao = 1.0 - float(steps) / float(maxSteps);
        float diff = 0.5 + 0.5 * dot(n, normalize(vec3(0.5, 0.8, -0.4)));
        col = mix(pal(log(o.w + 1e-3) * (0.3 + 0.4 * B.y) + o.x * 0.5 + B.z),
                  hueShift(pal(o.y + B.w), TAU * (0.25 + 0.5 * B.x) + dot(n, vec3(0.4, 0.7, 0.3)) * 2.0), 0.5);
        col *= (0.45 + 0.9 * diff) * (0.5 + 0.5 * ao);
        col += pal(o.z + 0.5) * pow(1.0 - abs(dot(n, rd)), 4.0) * (0.25 + 0.8 * uBeat);   // liserés au beat
    }
    col = mix(col, uPal[3] * 0.7, 1.0 - exp(-tt * (scaleCam ? 0.3 : uCam == 1 ? 0.05 : 0.2 / R)));
    fragColor = vec4(col, 1.0);
}
