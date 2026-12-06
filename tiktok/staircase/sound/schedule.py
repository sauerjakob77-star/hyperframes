"""Shared step schedule for The Staircase (picture and sound read the same moves)."""
NST = 20             # steps up to the platform
DUR = 0.55           # one stride (one foot from one step to the next one up)
GAP = 0.66           # start-to-start time of consecutive strides
E = [2.4, 6.6, 10.6, 14.4, 17.6]          # an excuse pops up
EX = ["TOO TIRED", "TOMORROW", "NOT READY", "NO TIME", "WHAT IF I FAIL?"]
T_SIT = 19.5          # top gives in under the weight


def _move(feet, d, plat):
    """feet = [lvl0, lvl1]; returns (leg, from, to)."""
    a, b = feet
    if d > 0:
        if max(a, b) >= plat:               # on the platform: bring the other foot alongside
            leg = 0 if a < b else 1
            return leg, feet[leg], max(a, b)
        leg = 0 if a <= b else 1
        return leg, feet[leg], max(a, b) + 1
    leg = 0 if a >= b else 1
    return leg, feet[leg], max(0, min(a, b) - 1)


def top_moves():
    """Top picks up every excuse and carries it: each one makes his strides slower,
    and from the second one on he has to stop and rest every few steps."""
    feet, out, rests, picks = [0, 0], [], [], []
    t, n, since = 0.15, 0, 0
    while True:
        dur = DUR * (1 + 0.15 * n)
        nxt = [e for e in E if e >= t - 0.95 and e not in picks]
        if nxt and t + dur > nxt[0] - 0.05:
            picks.append(nxt[0]); t = max(t, nxt[0]) + 1.0; n += 1; since = 0; continue
        if n >= 2 and since >= 2:
            r = 0.6 + 0.15 * n
            if not (nxt and t + r > nxt[0] - 0.05):
                rests.append([round(t, 3), round(t + r, 3)]); t += r; since = 0; continue
        if t + dur > T_SIT - 0.1: break
        leg, f0, f1 = _move(feet, 1, NST + 1)
        out.append([round(t, 3), leg, f0, f1, round(dur, 3)]); feet[leg] = f1
        t += dur + 0.1 + 0.08 * n; since += 1
    return out, rests


def bottom_moves(gap):
    feet, out, t = [0, 0], [], 0.15
    while not (feet[0] == feet[1] == NST + 1):
        for e in E:   # stand still to kick the excuse away
            if t < e + 0.75 and t + DUR > e - 0.05: t = e + 0.8
        leg, f0, f1 = _move(feet, 1, NST + 1)
        out.append([round(t, 3), leg, f0, f1, DUR]); feet[leg] = f1; t += gap
    return out


def _bottom():
    best = None
    for k in range(400):
        g = 0.55 + k * 0.001
        m = bottom_moves(g)
        end = m[-1][0] + DUR
        if best is None or abs(end - 20.1) < abs(best[1] - 20.1): best = (m, end)
    return best


BOT, T_ARR = _bottom()
TOP, RESTS = top_moves()
