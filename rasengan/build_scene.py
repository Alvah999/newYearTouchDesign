# RASENGAN - starter scene for TouchDesigner
# How to use: paste everything into a Text DAT, then right-click it > Run Script.
# It creates a new component called "rasengan" and changes nothing else.
# It also turns on your webcam (the "webcam" operator inside it).

RADIUS = 0.20            # size of the ball; the screen is 2 units wide
WIDTH, HEIGHT = 1280, 720

SHADER = '''
// RASENGAN: a spinning ball of blue energy, drawn over the camera image.
uniform vec4 uHand;   // x, y, charge, time. Charge is 0 to 1, or negative while releasing.
uniform vec4 uBall;   // radius, camera on (0 or 1), camera scale x, camera scale y
layout(location = 0) out vec4 fragColor;

const float SPIN = 7.0;        // rotation speed
const float STRANDS = 9.0;     // more = finer lines
const float GLOW = 1.0;        // light around the ball
const vec3 DEEP = vec3(0.03, 0.22, 1.00);
const vec3 CYAN = vec3(0.25, 0.75, 1.00);

float hash(vec3 p) {
    p = fract(p * 0.1031);
    p += dot(p, p.zyx + 31.32);
    return fract((p.x + p.y) * p.z);
}
float noise(vec3 p) {
    vec3 i = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    vec2 e = vec2(0.0, 1.0);
    return mix(mix(mix(hash(i), hash(i + e.yxx), f.x), mix(hash(i + e.xyx), hash(i + e.yyx), f.x), f.y),
               mix(mix(hash(i + e.xxy), hash(i + e.yxy), f.x), mix(hash(i + e.xyy), hash(i + e.yyy), f.x), f.y), f.z);
}
mat2 turn(float a) { float c = cos(a), s = sin(a); return mat2(c, -s, s, c); }

// Thin bright lines wrapped around a sphere, spinning about a tilted axis
float strands(vec3 p, float layer, float t) {
    p.xy = turn(layer * 1.3 + 0.4) * p.xy;
    p.yz = turn(layer * 2.1) * p.yz;
    p.xz = turn(t * (1.0 + 0.23 * layer) + p.y * 2.5) * p.xz;
    float n = noise(vec3(p.x * 1.6, p.y * STRANDS, p.z * 1.6) + layer * 17.0);
    return pow(1.0 - abs(2.0 * n - 1.0), 7.0);
}

void main() {
    vec2 uv = vUV.st;
    vec2 pos = (uv * 2.0 - 1.0) * vec2(1.0, 0.5625);
    float t = uHand.w;
    float charge = clamp(abs(uHand.z), 0.0, 1.0);
    float boom = uHand.z < 0.0 ? 1.0 - charge : 0.0;     // 0 to 1 while releasing
    float form = uHand.z < 0.0 ? 1.0 : smoothstep(0.0, 1.0, charge);
    float fade = 1.0 - boom;

    float R = max(uBall.x * form * (1.0 + 1.5 * boom), 0.001);
    R *= 1.0 + 0.025 * sin(t * 31.0) * form;             // unstable flicker
    vec2 d = (pos - uHand.xy) / R;
    float r = length(d), a = atan(d.y, d.x);

    // Background: the camera, darkened so the energy stands out
    vec3 cam = texture(sTD2DInputs[0], 0.5 + (uv - 0.5) * uBall.zw).rgb * uBall.y;
    vec3 colour = cam * mix(1.0, 0.45, form * fade);
    colour += vec3(0.004, 0.010, 0.030) * (1.0 - uBall.y);
    colour += cam * CYAN * 2.2 * form * fade * exp(-r * 0.75);   // light on your hand

    vec3 light = vec3(0.0);
    if (form > 0.01 && r < 1.0) {                        // the ball
        float z = sqrt(1.0 - r * r), lines = 0.0;
        for (int i = 0; i < 3; i++) {
            float k = float(i);
            lines += strands(vec3(d, z), k, t * SPIN);
            lines += 0.55 * strands(vec3(d, -z), k + 3.0, t * SPIN);
        }
        colour *= 1.0 - 0.75 * fade * smoothstep(1.0, 0.75, r);
        light += DEEP * (0.45 + 0.9 * pow(r, 4.0));
        light += mix(CYAN, vec3(1.0), 0.45) * lines * 0.75;
        light += vec3(0.75, 0.93, 1.0) * 2.6 * exp(-r * r * 9.0);
        light *= smoothstep(1.0, 0.93, r) * fade;
    }
    if (form > 0.01 && r < 5.0) {                        // glow and wind outside
        float outside = smoothstep(0.90, 1.05, r);
        light += mix(DEEP, CYAN, 0.35) * GLOW * outside * exp(-(r - 1.0) * 2.4) * 0.9 * fade;
        vec2 w = turn(t * SPIN * 0.8 + 3.0 * log(r + 0.05)) * (d / max(r, 0.001));
        float wind = pow(noise(vec3(w * 2.6, r * 4.0 - t * 2.0)), 5.0);
        light += CYAN * wind * 5.0 * outside * exp(-(r - 1.0) * 1.7) * fade;
    }
    if (boom > 0.0) {                                    // release: flash, ring, rays
        float q = length(pos - uHand.xy) / max(uBall.x, 0.001);
        float ring = q - 9.0 * sqrt(boom);
        light += CYAN * 1.8 * exp(-ring * ring * 5.0) * fade;
        float rays = pow(noise(vec3(cos(a) * 9.0, sin(a) * 9.0, 4.0)), 4.0);
        light += mix(CYAN, vec3(1.0), 0.4) * rays * 7.0 * exp(-q * 0.30) * smoothstep(0.0, -1.5, ring) * fade * fade;
        light += vec3(0.7, 0.9, 1.0) * 2.5 * pow(fade, 6.0) * exp(-q * 0.35);
    }
    fragColor = vec4(1.0 - (1.0 - min(colour, 1.0)) * exp(-light), 1.0);
}
'''

problems = []

def setp(node, **values):
    """Set parameters by name and note any this TouchDesigner version lacks."""
    for name, value in values.items():
        p = getattr(node.par, name, None)
        if p is None:
            problems.append(node.name + ': no parameter "' + name + '"')
            continue
        try:
            p.val = value
        except Exception as e:
            problems.append(node.name + '.' + name + ': ' + str(e))

def build():
    home = me.parent()
    name, n = 'rasengan', 2
    while home.op(name):
        name, n = 'rasengan' + str(n), n + 1
    box = home.create(baseCOMP, name)
    box.nodeX, box.nodeY = me.nodeX + 250, me.nodeY

    def make(kind, label, x, y):
        node = box.create(kind, label)
        node.nodeX, node.nodeY = x * 200, y * 150
        return node

    # The mouse is the hand for now. Holding the left button is a fist.
    mouse = make(mouseinCHOP, 'mouse', 0, 2)
    setp(mouse, output='normal', posxname='tx', posyname='ty', lbuttonname='fist')
    smooth = make(lagCHOP, 'smooth', 1, 2)
    setp(smooth, lag1=0.06, lag2=0.06)
    hand = make(nullCHOP, 'hand', 2, 2)
    # "power" follows the fist slowly: quick release, slower charge-up
    power = make(lagCHOP, 'power', 1, 1)
    setp(power, lag1=0.5, lag2=1.2)
    smooth.inputConnectors[0].connect(mouse)
    hand.inputConnectors[0].connect(smooth)
    power.inputConnectors[0].connect(mouse)

    webcam = make(videodeviceinTOP, 'webcam', 2, 0)
    code = make(textDAT, 'ball_code', 3, -1)
    # Here the ball settings are fixed numbers: radius, camera on, mirrored, height
    code.text = SHADER.replace('uniform vec4 uBall;',
                               'const vec4 uBall = vec4(' + str(float(RADIUS)) + ', 1.0, -1.0, 1.0);')
    ball = make(glslTOP, 'ball', 3, 0)
    for extra in list(ball.docked):
        extra.destroy()
    setp(ball, pixeldat=code, outputresolution='custom', resolutionw=WIDTH, resolutionh=HEIGHT,
         vec0name='uHand')
    ball.inputConnectors[0].connect(webcam)
    exprs = {
        'x': "op('hand')['tx']",
        'y': "op('hand')['ty'] * 0.5625",
        'z': "(-1 if op('hand')['fist'] > 0.5 else 1) * (1 - op('power')['fist'])",
        'w': 'absTime.seconds',
    }
    for axis, expr in exprs.items():
        p = getattr(ball.par, 'vec0value' + axis, None)
        if p is None:
            problems.append('ball: no parameter "vec0value' + axis + '"')
        else:
            p.expr = expr

    out = make(nullTOP, 'OUT', 4, 0)
    out.inputConnectors[0].connect(ball)
    out.viewer = True
    print('Built ' + box.path + '. Go inside it and look at OUT.')
    print('Problems: ' + ('none' if not problems else ''))
    for line in problems:
        print('  - ' + line)

build()
