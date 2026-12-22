"""실사 칸과 그림을 같은 움직임에 묶는다. plan.json을 만드는 스크립트에서 불러 쓴다. 그림 쪽 짝은 rig.tsx다.

    import sys; sys.path.insert(0, ".")          # 프로젝트 루트에서 실행한다
    from workshop.materials import rig

    # 날아가는 그림에 뚫린 창 세 개. 창의 좌표는 그림의 중심에서 잰다
    move = rig.glide([(10, 900, 580, 1.2, -11), (12, 930, 540, .85, -11), (14, 2600, 200, 1, -20)])
    holes = [rig.circle(-475, 0, 189), rig.circle(0, 0, 189), rig.box(290, -160, 370, 320)]
    shot = {"at": 10, "panels": rig.panels(move, holes, [{"view": [...]}, {"view": [...]}, {"view": [...]}])}
    layer = {"src": "gfx/ship", "at": 10, "end": 14, "props": {"rig": rig.props(move, holes)}}

    # 베이스가 셀수록 내려앉는 칸. 반대로 움직이는 칸은 부호만 바꾼다
    pull = rig.spring(json.load(open("<작품>/music/S001.json")), "bass", 10, 40)
    left, right = rig.sway(pull, lambda v: (520, 540 + 120 * v)), rig.sway(pull, lambda v: (1400, 540 - 60 * v, 1, -4 * v))

시간은 곡 시작부터의 초, 좌표는 1920×1080이다. 샷과 그래픽의 fps를 같게 두면 칸과 그림이 같은 프레임에서 바뀐다.
"""
import math

STEP = .05


def _ease(kind, v):
    """엔진의 plan.h에 있는 ease와 같은 계산."""
    v = min(1, max(0, v))
    return {"linear": v, "in": v ** 3, "out": 1 - (1 - v) ** 3, "snap": 1 if v >= 1 else 1 - 2 ** (-10 * v),
            "back": 1 + 2.70158 * (v - 1) ** 3 + 1.70158 * (v - 1) ** 2, "hold": float(v >= 1)}.get(kind, v * v * (3 - 2 * v))


def _row(t, x, y, scale=1, rot=0):
    return [round(t, 4), round(x, 2), round(y, 2), round(scale, 5), round(rot, 3)]


def glide(keys, step=STEP):
    """(시각, x, y[, 배율, 각도, ease]) 사이를 잇는다. ease는 앞 자리에서 그 자리로 올 때의 느낌이다."""
    keys = [(*k, *(1, 0, "inOut")[len(k) - 3:]) for k in keys]
    out = [_row(*keys[0][:5])]
    for a, b in zip(keys, keys[1:]):
        n = 1 if a[1:5] == b[1:5] else max(1, math.ceil((b[0] - a[0]) / step))
        for i in range(1, n + 1):
            m = _ease(b[5], i / n)
            out.append(_row(a[0] + (b[0] - a[0]) * i / n, *(p + (q - p) * m for p, q in zip(a[1:5], b[1:5]))))
    return out


def spring(music, who, start, end, rate=1.0, damp=.36, gain=1.45, step=STEP):
    """악기 소리의 세기를 스프링으로 따라간 값 [(시각, 0..1 안팎)]. music은 음악 지도, who는 all 또는 연주자 이름.
    rate 1초에 흔들리는 횟수, damp 0이면 계속 흔들리고 1이면 출렁이지 않는다, gain 작은 소리에 반응하는 정도."""
    level, gap = music["energy"][who], music["energy"]["step"]

    def heard(t):
        z = min(max(t / gap, 0), len(level) - 1.001)
        return min(1, gain * (level[int(z)] + (level[int(z) + 1] - level[int(z)]) * (z - int(z))))
    fine, w = 1 / 240, 2 * math.pi * rate
    t = max(0, start - 4 / rate)                      # 조금 앞에서 출발해 구간 첫머리에도 자연스럽게 흔들린다
    x, v, out, due = heard(t), 0, [], start
    while due <= end + step:
        while t < due:
            v += (w * w * (heard(t) - x) - 2 * damp * w * v) * fine
            x += v * fine
            t += fine
        out.append((round(due, 4), round(x, 4)))
        due += step
    return out


def sway(values, place):
    """spring의 값마다 place(값)이 돌려준 (x, y[, 배율, 각도])에 놓는다."""
    return [_row(t, *place(v)) for t, v in values]


def circle(x, y, r):
    return {"x": x, "y": y, "r": r}


def box(x, y, w, h):
    return {"points": [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]}


def shape(*points):
    return {"points": [list(p) for p in points]}


def _outline(hole, bleed):
    """창보다 bleed만큼 넓은 다각형. 넓은 부분은 그림 뒤에 숨는다."""
    if "r" in hole:
        n, r = 40, (hole["r"] + bleed) / math.cos(math.pi / 40)
        return [(hole["x"] + r * math.cos(2 * math.pi * i / n), hole["y"] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    p = hole["points"]
    cx, cy = (sum(q[i] for q in p) / len(p) for i in (0, 1))
    return [(x + math.copysign(bleed, x - cx), y + math.copysign(bleed, y - cy)) for x, y in p]


def panels(track, holes, cells, bleed=5):
    """창마다 화면 칸 하나. cells는 칸의 view, grade 같은 항목이다."""
    out = []
    for hole, cell in zip(holes, cells, strict=True):
        rows, edge = [], _outline(hole, bleed)
        for t, x, y, s, rot in track:
            c, n = s * math.cos(math.radians(rot)), s * math.sin(math.radians(rot))
            rows.append({"t": t, "ease": "linear", "points": [[round(x + u * c - v * n, 1), round(y + u * n + v * c, 1)] for u, v in edge]})
        out.append({"shape": rows, **cell})
    return out


def props(track, holes=()):
    """그래픽의 props에 넣어 rig.tsx의 Ride와 Punch에 넘긴다."""
    return {"track": track, "holes": list(holes)}
