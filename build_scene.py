# NEW YEAR PARTICLES - starter scene for TouchDesigner
# How to use: paste everything into a Text DAT, then right-click it > Run Script.
# It creates a new component called "newyear" and changes nothing else.

PARTICLES = 128          # 128 x 128 = 16,384 particles. Slow? Try 96 or 64.
WIDTH, HEIGHT = 1280, 720

SIM = '''
// Moves every particle. One pixel = one particle: xy = position, zw = velocity.
uniform vec4 uHand;      // x, y, fist (0 or 1), time
layout(location = 0) out vec4 fragColor;

const float DT = 1.0 / 60.0;
const float REACH = 0.50;       // how far the open hand pulls
const float PULL = 0.045;       // how strongly it pulls
const float SWIRL = 0.030;      // how much the snow spins around the hand
const float BURST = 1.30;       // firework speed

float hash(vec2 p) {
    vec3 q = fract(vec3(p.xyx) * 0.1031);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}

void main() {
    ivec2 cell = ivec2(gl_FragCoord.xy);
    vec4 s = texelFetch(sTD2DInputs[0], cell, 0);
    vec2 pos = s.xy, vel = s.zw;
    float r1 = hash(vec2(cell) + 0.5), r2 = hash(vec2(cell) + 217.3), r3 = hash(vec2(cell) + 431.7);
    float t = uHand.w;

    if (all(equal(s.xyz, vec3(0.0)))) {          // first frame: scatter
        pos = vec2(r1 * 2.0 - 1.0, (r3 * 2.0 - 1.0) * 0.6);
        vel = vec2(0.0, -0.05);
    }

    // Snow: ease back towards a gentle, wavy fall
    vec2 wind = vec2(0.06 * sin(t * 0.7 + r1 * 6.28 + pos.y * 4.0), -(0.05 + 0.10 * r2));
    vel = mix(vel, wind, 0.02);

    vec2 d = uHand.xy - pos;
    float dist = length(d) + 0.0001;
    vec2 dir = d / dist;

    if (uHand.z < 0.5) {                         // open hand: gather and spin
        float k = smoothstep(REACH, 0.0, dist);
        vel += k * (dir * PULL + vec2(-dir.y, dir.x) * SWIRL * smoothstep(0.0, 0.2, dist));
        vel *= mix(1.0, 0.93, k);
    } else if (dist < 0.16) {                    // fist: firework
        float a = 6.28318 * r1;
        vel = vec2(cos(a), sin(a)) * BURST * (0.25 + 0.75 * sqrt(r2));
    }

    pos += vel * DT;
    if (pos.y < -0.6) { pos.y = 0.6; pos.x = hash(vec2(cell) + fract(t) * 91.0) * 2.0 - 1.0; }
    if (pos.x >  1.05) pos.x -= 2.1;
    if (pos.x < -1.05) pos.x += 2.1;
    fragColor = vec4(pos, vel);
}
'''

COLOUR = '''
// Colours every particle: icy snow, gold near the hand, festive when fast.
uniform vec4 uHand;
layout(location = 0) out vec4 fragColor;

float hash(vec2 p) {
    vec3 q = fract(vec3(p.xyx) * 0.1031);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}

void main() {
    ivec2 cell = ivec2(gl_FragCoord.xy);
    vec4 s = texelFetch(sTD2DInputs[0], cell, 0);
    float r1 = hash(vec2(cell) + 3.1), r2 = hash(vec2(cell) + 217.3);

    vec3 snow = vec3(0.70, 0.86, 1.00) * (0.08 + 0.55 * r2 * r2);
    vec3 gold = vec3(1.00, 0.68, 0.22) * 0.55;
    vec3 fire = vec3(1.00, 0.72, 0.25);                // gold
    if (r1 > 0.45) fire = vec3(1.00, 0.16, 0.14);      // red
    if (r1 > 0.70) fire = vec3(0.15, 0.85, 0.40);      // green
    if (r1 > 0.88) fire = vec3(0.90, 0.95, 1.00);      // white

    float near = smoothstep(0.35, 0.05, length(uHand.xy - s.xy));
    vec3 c = mix(snow, gold, near * (1.0 - step(0.5, uHand.z)));
    c = mix(c, fire, smoothstep(0.45, 0.75, length(s.zw)));
    fragColor = vec4(c, 1.0);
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
    name, n = 'newyear', 2
    while home.op(name):
        name, n = 'newyear' + str(n), n + 1
    box = home.create(baseCOMP, name)
    box.nodeX, box.nodeY = me.nodeX + 250, me.nodeY

    def make(kind, label, x, y):
        node = box.create(kind, label)
        node.nodeX, node.nodeY = x * 200, y * 150
        return node

    def link(target, *sources):
        for i, src in enumerate(sources):
            target.inputConnectors[i].connect(src)

    # 1. The "hand" (the mouse for now; MediaPipe replaces it in Step 3)
    mouse = make(mouseinCHOP, 'mouse', 0, 4)
    setp(mouse, output='normal', posxname='tx', posyname='ty', lbuttonname='fist')
    smooth = make(lagCHOP, 'smooth', 1, 4)
    setp(smooth, lag1=0.08, lag2=0.08)
    hand = make(nullCHOP, 'hand', 2, 4)
    link(smooth, mouse)
    link(hand, smooth)

    # 2. Particle simulation (a feedback loop)
    def shader(label, code, x, y):
        text = make(textDAT, label + '_code', x, y - 1)
        text.text = code
        node = make(glslTOP, label, x, y)
        for extra in list(node.docked):
            extra.destroy()
        setp(node, pixeldat=text, outputresolution='custom',
             resolutionw=PARTICLES, resolutionh=PARTICLES, format='rgba32float')
        new = getattr(node.par, 'vec0name', None) is not None
        setp(node, **{'vec0name' if new else 'uniname0': 'uHand'})
        exprs = ["op('hand')['tx']", "op('hand')['ty'] * 0.5625", "op('hand')['fist']", 'absTime.seconds']
        for axis, expr in zip('xyzw', exprs):
            pname = ('vec0value' if new else 'value0') + axis
            p = getattr(node.par, pname, None)
            if p is None:
                problems.append(label + ': no parameter "' + pname + '"')
            else:
                p.expr = expr
        return node

    seed = make(constantTOP, 'seed', 0, 2)
    setp(seed, colorr=0, colorg=0, colorb=0, alpha=0, outputresolution='custom',
         resolutionw=PARTICLES, resolutionh=PARTICLES, format='rgba32float')
    loop = make(feedbackTOP, 'loop', 1, 2)
    sim = shader('sim', SIM, 2, 2)
    colour = shader('colour', COLOUR, 3, 2)
    link(loop, seed)
    link(sim, loop)
    link(colour, sim)
    setp(loop, top=sim)

    # 3. Draw one small dot per particle
    mat = make(constantMAT, 'glowmat', 4, 4)
    setp(mat, blending=True, srcblend='sa', destblend='one', depthtest=False, depthwriting=False)
    geo = make(geometryCOMP, 'dots', 4, 3)
    for child in list(geo.children):
        child.destroy()
    dot = geo.create(circleSOP, 'dot')
    setp(dot, type='poly', radx=0.0028, rady=0.0028, divs=6)
    dot.display = dot.render = True
    setp(geo, material=mat, instancing=True, instanceop=sim, instancetx='r', instancety='g',
         instancecolorop=colour, instancer='r', instanceg='g', instanceb='b')
    cam = make(cameraCOMP, 'cam', 5, 4)
    setp(cam, projection='ortho', orthowidth=2)
    draw = make(renderTOP, 'draw', 5, 2)
    setp(draw, camera=cam, geometry=geo, outputresolution='custom',
         resolutionw=WIDTH, resolutionh=HEIGHT, format='rgba16float')

    # 4. Light trails and glow
    past = make(feedbackTOP, 'past', 6, 1)
    fade = make(levelTOP, 'fade', 7, 1)
    setp(fade, brightness1=0.90)
    trails = make(compositeTOP, 'trails', 8, 2)
    setp(trails, operand='maximum', format='rgba16float')
    link(past, draw)
    link(fade, past)
    link(trails, draw, fade)
    setp(past, top=trails)
    glow = make(blurTOP, 'glow', 9, 1)
    setp(glow, size=14)
    final = make(compositeTOP, 'final', 10, 2)
    setp(final, operand='add')
    link(glow, trails)
    link(final, trails, glow)
    out = make(nullTOP, 'OUT', 11, 2)
    link(out, final)
    out.viewer = True

    loop.par.resetpulse.pulse()
    past.par.resetpulse.pulse()
    print('Built ' + box.path + '. Double-click it and look at OUT.')
    print('Problems: ' + ('none' if not problems else ''))
    for line in problems:
        print('  - ' + line)

build()
