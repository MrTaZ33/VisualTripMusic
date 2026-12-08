// Tunnel : on avance sans fin, le tunnel prend des virages (le point de fuite se déplace), parois fractales.
void main() {
    vec4 A = shapeA(), B = shapeB();
    vec2 p = centered();
    float t = camT() * 1.2;
    vec2 bend = 0.3 * vec2(sin(t * 0.3 + A.x * 6.0), cos(t * 0.23 + B.w * 6.0));
    p -= bend * (1.0 - clamp(length(p) * 1.5, 0.0, 1.0));   // le fond se décale plus que les bords : virage
    if (uCam == 2 || uCam == 4) p = rot(t * 0.05 * (B.x - 0.5)) * p; // roulis

    float r = length(p), a = atan(p.y, p.x);
    float depth = 0.3 / max(r, 1e-3) + t;
    float ang = a / TAU * max(floor(uSym), 2.0) + 0.2 * sin(depth * 0.3);
    // Cellules à peu près carrées sur la paroi : sinon le motif s'étire en simples rayons
    vec2 q = abs(fract(vec2(ang, depth * max(floor(uSym), 2.0) * 0.5 * (0.6 + 0.8 * A.y) / TAU * 3.0)) - 0.5) * 2.0;

    vec2 z = q * (0.8 + A.z);
    float acc = 0.0;
    for (int i = 0; i < 6; i++) {
        z = abs(z) / dot(z, z) - vec2(0.6 + 0.3 * B.y, 0.5);
        acc += exp(-length(z) * 2.0);
    }
    vec3 col = pal(depth * 0.05 + acc * 0.3 + B.z) * (0.15 + 0.9 * clamp(acc * 0.35, 0.0, 1.3));

    float ring = exp(-abs(fract(depth * 0.25 - uPhase) - 0.5) * 40.0);   // anneau lancé au beat
    col += pal(depth * 0.05 + 0.5) * ring * uBeat * 1.2;
    col *= smoothstep(0.02, 0.3, r);
    col += pal(t * 0.02) * exp(-r * 14.0) * 0.5;                          // lumière au bout du tunnel
    fragColor = vec4(col, 1.0);
}
