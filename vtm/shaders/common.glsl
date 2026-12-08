uniform vec2 uRes;
uniform float uMotion;   // horloge musicale (avance au rythme du morceau)
uniform float uBeat;     // impulsion de beat, 1 au beat puis décroît
uniform float uPhase;    // position dans le beat courant [0,1]
uniform float uBass, uMid, uHigh, uEnergy;
uniform vec3 uPal[4];    // palette cosinus : a + b·cos(2π(c·t + d))
uniform vec4 uParams;    // paramètres de scène tirés par la graine

out vec4 fragColor;

#define TAU 6.28318530718

vec3 pal(float t) { return uPal[0] + uPal[1] * cos(TAU * (uPal[2] * t + uPal[3])); }

vec2 centered() { return (gl_FragCoord.xy - 0.5 * uRes) / min(uRes.x, uRes.y); }

mat2 rot(float a) { float c = cos(a), s = sin(a); return mat2(c, -s, s, c); }
