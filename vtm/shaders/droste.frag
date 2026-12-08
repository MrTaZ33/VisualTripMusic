// Zoom infini bouclé (effet Droste) : en coordonnées log-polaires, chaque anneau est une copie réduite
// du précédent ; en avançant sur l'horloge musicale on tombe sans fin vers le centre.
void main() {
    vec4 A = shapeA(), B = shapeB();
    vec2 p = rot(camT() * 0.03) * centered();
    float r = length(p) + 1e-5, a = atan(p.y, p.x);
    float n = max(floor(uSym), 2.0);
    float scale = log(1.6 + 2.5 * A.x);           // réduction d'un anneau au suivant
    float twist = (B.x - 0.5) * 2.0;               // 0 = anneaux, sinon spirale
    float u = log(r) / scale + a / TAU * twist + camT() * 0.18;
    float v = a / TAU * n;
    vec2 q = abs(fract(vec2(u, v)) - 0.5) * 2.0;   // cellule symétrique → pas de couture

    // Motif fractal (kaliset) dans chaque cellule
    vec2 z = q * (0.7 + 0.8 * A.z);
    float acc = 0.0, minD = 1e9;
    for (int i = 0; i < 7; i++) {
        z = abs(z) / dot(z, z) - vec2(0.5 + 0.5 * A.y, 0.4 + 0.5 * B.y);
        float d = length(z);
        minD = min(minD, d);
        acc += exp(-d * 5.0);
    }
    vec3 col = pal(acc * 0.25 + floor(u) * 0.13 + B.z + uMotion * 0.02);
    col *= 0.4 + 0.8 * clamp(acc * 0.3, 0.0, 1.2) * (0.5 + 0.7 * exp(-minD * 30.0));
    col *= mix(0.4, 1.0, smoothstep(0.0, 0.06, r)); // le point de fuite est plus profond
    col *= 0.85 + 0.5 * uBeat;
    fragColor = vec4(col, 1.0);
}
