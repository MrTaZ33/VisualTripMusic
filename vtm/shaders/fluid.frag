// Motifs liquides : un bruit déformé par lui-même (domain warping) qui coule et respire avec les basses,
// rendu en aplats nets (courbes de niveau).
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float fbm(vec2 p) {
    float v = 0.0, a = 0.5;
    for (int i = 0; i < 5; i++) { v += a * noise(p); p = rot(0.5) * p * 2.02; a *= 0.5; }
    return v;
}

void main() {
    vec4 A = shapeA(), B = shapeB();
    vec2 p = cam2d(centered(), 1.5 + 2.5 * A.x);
    if (B.w > 0.55 && uSym >= 3.0) {  // version kaléidoscopique
        float s = TAU / uSym, a = abs(mod(atan(p.y, p.x), s) - 0.5 * s);
        p = length(p) * vec2(cos(a), sin(a));
    }
    float t = uMotion * 0.12;
    vec2 q = vec2(fbm(p + vec2(0.0, t)), fbm(p + vec2(5.2, 1.3) - 0.7 * t));
    vec2 r = vec2(fbm(p + 4.0 * q + vec2(1.7, 9.2) + 0.3 * t + 0.6 * uBass), fbm(p + 4.0 * q + vec2(8.3, 2.8) - 0.2 * t));
    float f = fbm(p + (2.0 + 3.0 * A.y) * r);

    // Aplats de couleur aux bords nets (courbes de niveau) + liseré fin : pas de flou
    float bands = 3.0 + 5.0 * A.z, lv = f * bands + 0.5 * length(r);
    vec3 col = pal(floor(lv) / bands * (1.0 + 2.0 * B.x) + B.y + uMotion * 0.02);
    col *= 0.6 + 0.4 * fract(lv);
    float edge = abs(fract(lv) - 0.5) * 2.0;
    col = mix(col, pal(f + 0.5) * 1.2, (1.0 - smoothstep(0.9, 0.9 + 2.0 * fwidth(lv), edge)) * (0.5 + 0.4 * B.z));
    col *= 0.85 + 0.5 * uBeat;
    fragColor = vec4(col, 1.0);
}
