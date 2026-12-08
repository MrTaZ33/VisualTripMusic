// Plongeon infini dans l'ensemble de Mandelbrot : zoom exponentiel vers un point remarquable.
// À la limite de précision du GPU (×3000), fondu enchaîné vers le point suivant : la chute ne s'arrête jamais.
const int NPTS = 6;
const vec2 PTS[NPTS] = vec2[](
    vec2(-0.743643887, 0.131825904),      // vallée des hippocampes
    vec2(-0.10109636, 0.95628651),        // spirale
    vec2(0.00164372, -0.82246763),        // spirale
    vec2(-1.40115519, 0.0),               // point de Feigenbaum (auto-similaire)
    vec2(-0.77568377, 0.13646737),        // spirale double
    vec2(0.27322626, 0.59515334)          // vallée
);

vec3 mandel(vec2 p, int idx, float k) {
    float zoomLog = k * 8.0;  // e^8 ≈ 3000
    vec2 c = PTS[idx] + p * 2.5 * exp(-zoomLog);
    float maxi = (120.0 + 45.0 * zoomLog) * (0.6 + 0.6 * uDetail);
    vec2 z = vec2(0.0);
    float n = 0.0;
    for (int i = 0; i < 700; i++) {
        if (float(i) >= maxi) break;
        z = vec2(z.x * z.x - z.y * z.y, 2.0 * z.x * z.y) + c;
        if (dot(z, z) > 256.0) break;
        n++;
    }
    if (n >= maxi) return uPal[3] * 0.4;
    float sn = n - log2(log2(dot(z, z))) + 4.0;
    vec3 col = pal(sqrt(sn) * (0.15 + 0.2 * uShape2.x) + float(idx) * 0.17 + uMotion * 0.02);
    return col * (0.35 + 0.65 * smoothstep(0.0, 25.0, sn)) * (0.8 + 0.2 * cos(sn * 0.5));
}

void main() {
    vec4 A = shapeA();
    vec2 p = rot(camT() * 0.03 + A.x * TAU) * centered();
    float phase = camT() * 0.02 * (0.7 + uBass * 0.3) + A.y * float(NPTS);
    float k = fract(phase);
    int idx = int(mod(floor(phase), float(NPTS)));
    vec3 col = mandel(p, idx, k);
    if (k > 0.88) {  // fondu vers le début du plongeon suivant
        col = mix(col, mandel(p, (idx + 1) % NPTS, 0.0), smoothstep(0.88, 1.0, k));
    }
    col *= 0.85 + 0.5 * uBeat;
    fragColor = vec4(col, 1.0);
}
