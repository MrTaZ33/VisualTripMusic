uniform vec2 uRes;
uniform float uMotion;   // horloge musicale (avance au rythme du morceau)
uniform float uBeat;     // impulsion de beat déjà dosée par la variable « flash »
uniform float uPhase;    // position dans le beat courant [0,1]
uniform float uBass, uMid, uHigh, uEnergy;
uniform vec3 uPal[4];    // 4 couleurs ; la 4e est la couleur sombre (contraste)
uniform vec4 uShape, uShape2;          // 8 paramètres de forme ∈ [0,1] tirés par la graine
uniform float uSym, uDetail, uCamSpeed, uEvolve;
uniform int uCam;        // 0 plongeon, 1 travelling, 2 orbite, 3 dérive, 4 caméra portée, 5 échelle infinie (3D)
uniform float uBeats;    // compteur continu de beats (beat n → n.0)
uniform float uColor;    // horloge des couleurs (pas au beat et à la mesure), ajoutée à pal()
uniform int uSync;       // 1 = mouvements calés sur les beats, 0 = horloge fluide
uniform float uSym3;     // secteurs du repli symétrique 3D (1 = pas de repli)

out vec4 fragColor;

#define TAU 6.28318530718

mat2 rot(float a) { float c = cos(a), s = sin(a); return mat2(c, -s, s, c); }

// Palette cyclique entre les 4 couleurs (transitions douces)
vec3 pal(float t) {
    t = fract(t + uColor) * 4.0;
    int i = int(t);
    return mix(uPal[i], uPal[(i + 1) % 4], smoothstep(0.0, 1.0, fract(t)));
}

// Rotation de teinte (autour de l'axe gris) : élargit la gamme de couleurs au-delà des 4 de la palette
vec3 hueShift(vec3 c, float a) {
    const vec3 k = vec3(0.57735);
    return c * cos(a) + cross(k, c) * sin(a) + k * dot(k, c) * (1.0 - cos(a));
}

vec2 centered() { return (gl_FragCoord.xy - 0.5 * uRes) / min(uRes.x, uRes.y); }

// Formes qui dérivent lentement selon « evolution » : 0 = figées, 1 = se transforment en continu
vec4 shapeA() { return uShape + 0.03 * uBeat + uEvolve * 0.15 * sin(uMotion * vec4(0.05, 0.07, 0.04, 0.06) + vec4(0, 1, 2, 3)); }
vec4 shapeB() { return uShape2 + uEvolve * 0.15 * sin(uMotion * vec4(0.03, 0.05, 0.06, 0.04) + vec4(4, 5, 6, 7)); }

// Horloge de la caméra : en mode beat, elle avance par poussées (rapide juste après le kick, lente avant le
// suivant), une distance fixe par beat → la vitesse suit exactement le BPM.
float beatTime() { float f = fract(uBeats); return floor(uBeats) + 0.5 * f + 0.5 * (1.0 - pow(1.0 - f, 3.0)); }
float camT() { return (uSync == 1 ? 0.6 * beatTime() : uMotion) * uCamSpeed; }

// Repli polaire autour de l'axe z en n secteurs (symétrie kaléidoscopique en 3D)
vec3 symFold(vec3 p, float n) {
    if (n < 2.0) return p;
    float s = TAU / n, a = mod(atan(p.y, p.x) + 0.5 * s, s) - 0.5 * s;
    return vec3(length(p.xy) * vec2(cos(a), sin(a)), p.z);
}

// Caméra 2D : transforme les coordonnées écran en coordonnées du motif
vec2 cam2d(vec2 p, float zoom) {
    float t = camT();
    if (uCam == 0) {          // plongeon : on s'enfonce puis on ressort, en tournant
        p *= zoom * pow(0.25, 0.5 + 0.5 * sin(t * 0.09));
        p = rot(t * 0.04) * p;
    } else if (uCam == 1) {   // travelling : la caméra glisse le long d'un chemin
        p = p * zoom + zoom * 0.45 * vec2(sin(t * 0.13), sin(t * 0.09 + 1.3));
    } else if (uCam == 2) {   // orbite : rotation continue
        p = rot(t * 0.1) * p * zoom;
    } else if (uCam == 3) {   // dérive : lente, flottante
        p = rot(0.4 * sin(t * 0.05)) * p * zoom * (1.0 + 0.1 * sin(t * 0.07)) + 0.12 * zoom * vec2(sin(t * 0.06), cos(t * 0.045));
    } else {                  // caméra portée : petits à-coups calés sur le beat
        p = p * zoom + zoom * 0.025 * vec2(sin(t * 2.7 + 6.0 * uPhase), cos(t * 2.1)) * (0.4 + uBeat);
    }
    return p;
}

vec3 lookAt(vec3 ro, vec3 target, vec2 uv, float fov) {
    vec3 fw = normalize(target - ro), rt = normalize(cross(vec3(0, 1, 0), fw)), up = cross(fw, rt);
    return normalize(fw * fov + uv.x * rt + uv.y * up);
}
