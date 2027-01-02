"""Writes story.json for "You split in two when you are scared". sam = the real one (band-aid on the right of the picture); samb... and the crowds = mirrored copies. He waves exactly three times: shots c8, c53, c67."""
import json, os
shots = []
def shot(a, b, set_, cast=None, cam=None, fx=None, **k):
    s = {'c': [a, b], 'set': set_}
    if set_ == 'park': s['setOpts'] = {'nofountain': True}
    if set_ == 'plaza': s['setOpts'] = {'open': True, 'nofountain': True}
    if set_ == 'classroom': s['setOpts'] = {'nodesks': True, 'board': 'TOWN'}
    if set_ in ('suburb', 'school', 'plaza', 'park', 'downtown', 'farm'): s['extras'] = {'walkers': 0}
    if set_ in ('kitchen', 'bedroom'): s['exposure'] = .78
    if set_ == 'classroom': s['exposure'] = .85
    if cast: s['cast'] = cast
    s['camera'] = cam or {}
    if fx: s['fx'] = fx
    if 'crowd' in k: s['extras'] = {'walkers': 0, 'crowd': k.pop('crowd')}
    s.update(k); shots.append(s)
def A(expr, spot=None, at=None, do=None, **k):
    d = {'expr': expr}
    if spot: d['spot'] = spot
    if at: d['at'] = at
    if do: d['do'] = do
    d.update(k); return d
def D(n, at=0, dur=1.5, **k): return {'do': n, 'at': at, 'dur': dur, **k}
def X(e, at): return {'expr': e, 'at': at}
def C(on, shot='medium', move='push', **k): return {'on': on, 'shot': shot, 'move': move, **k}
def RAW(p0, l0, p1, l1=None, f=50, f1=None, S=10, **k): return {'raw': {'from': {'pos': p0, 'look': l0, 'fov': f}, 'to': {'pos': p1, 'look': l1 or l0, 'fov': f1 or f}, 'S': S}, **k}
def ST(n, at, pos, size=.24, **k): return {'sticker': n, 'at': at, 'pos': pos, 'size': size, **k}
def POP(t, at, color='#ffd21f', pos=(.5, .15), size=.15, **k): return {'pop': t, 'at': at, 'color': color, 'pos': list(pos), 'size': size, **k}
GAIN = {'camera': .85, 'slurp': 1.3, 'crowd_gasp': 1.6, 'heartbeats': 1.2, 'glass_clink': 2.5, 'laugh_toon': 1.5, 'harp_up': 1.25, 'bell_tower': 1.2, 'breaker': 1.15, 'dogs_bark': 1.15, 'gasp_hit': 1.9, 'whoosh': 1.25, 'tape': 2.2, 'sand_pour': 2.5, 'sparkle': 1.3, 'applause': 2, 'rubble_fall': 1.4, 'whisper': 1.4}  # the real recordings have to come through
def SF(n, at=0, gain=1, rate=None): return {'sfx': n, 'at': at, 'gain': round(gain * GAIN.get(n, 1), 3), **({'rate': rate} if rate else {})}
def PR(t, at, **k): return {'type': t, 'at': at, **k}
POSE = lambda aR=None, aL=None, at=0, dur=20, fade=.01, **k: D('pose', at, dur, fade=fade, pose={**({'aR': aR} if aR else {}), **({'aL': aL} if aL else {}), **k})
ROW = lambda n, z=0, yaw=0, **k: {'walkers': 0, 'crowd': {'n': n, 'rows': max(1, round(n / 7)), 'center': [0, 0, z], 'yaw': yaw, 'spacing': 2.8, **k}}
SH = lambda a, at, d=.4: {'shake': a, 'at': at, 'dur': d, 'sfx': False}
PUFF = lambda at, at0, **k: PR('pepper', at, at0=at0, **{'n': 1, 'clouds': 16, 'cloud': '#ffffff', 'reach': 2.4, 'wide': 2.6, 'dur': .5, 'life': .7, 'cs': 1.8, 'dir': [0, .5, .3], **k})


SAM = {'preset': 'hero', 'extras': ['bandaid']}
COPY = {'preset': 'hero', 'extras': ['bandaidL']}
MIA = {'preset': 'sister'}
GARY = {'skin': '#f1c9a5', 'top': 'plaid', 'shirt': '#2f9e57', 'pants': '#6b4a2e', 'hair': 'short', 'hairColor': '#d9661f', 'extras': ['stache']}
MAYOR = {'preset': 'mayor', 'skin': '#f1c9a5', 'hair': 'bald', 'hat': 'top', 'hatColor': '#141418', 'oldman': True, 'extras': [], 'shirt': '#6a2fb0', 'accent': '#ffd21f', 'chain': True}
GRAN = {'preset': 'grandma'}
TEACH = {'preset': 'teacher'}
import random
TWR = PR('clocktower', [0, 0, -9], noon=True)
RUN = lambda to, at=0, dur=2, **k: {'do': 'run', 'at': at, 'to': to, 'dur': dur, **k}
def TEAR(at, dx, copy=False, **k): return {'tear': {'at': at, 'dx': dx, **({'copy': True} if copy else {}), **k}}
POPS = lambda at, g=1: [SF('pop', at, .95 * g), SF('pop_mouth', at, 1.1 * g), SF('cork_pop', at, .6 * g)]
def grid(n, rows, cx, cz, sp=2.6, dz=2.5, yaw=0, cast='copy', seed=1, skip=(), jit=.35, scale=1, rowup=0):
    """list of crowd members, nearest to the middle of the front row first; skip = [[x, z, radius], ...] is kept free"""
    r = random.Random(seed); out = []; per = -(-n // rows)
    for j in range(rows):
        for i in range(per + 3):
            x = cx + (i - (per + 2) / 2) * sp + (j % 2) * sp * .5 + r.uniform(-jit, jit); z = cz - j * dz + r.uniform(-jit, jit)
            if any((x - a) ** 2 + (z - b) ** 2 < q * q for a, b, q in skip): continue
            out.append([round(x, 2), round(z, 2), round(yaw + r.uniform(-9, 9), 1), cast, scale])
    out.sort(key=lambda m: abs(m[0] - cx) + .9 * abs(cz - m[1])); return out[:n]
CR = lambda lst, e='smile', do=None, **k: {'list': lst, 'expr': e, **({'do': do} if do else {}), **k}
UP = {'aR': [-3.0, 0, -.06]}
ME = {'aR': [-1.25, 1.15, 0]}
# --------------------------------------------------------------- hook: spider on the nose, torn in two, four, eight
SPN = [-1.42, 4.72, 8.7]   # nose to nose with him
HPOS = [[-1.75, 7.6, 14], [1.75, 7.6, -14], [-3.4, 5.0, 10], [3.4, 5.0, -10], [0, 4.6, 0], [-5.2, 2.2, 8], [5.2, 2.2, -8], [1.8, 1.9, 0], [-1.9, 1.8, 0]]
H0, H0L = [-.5, 4.75, 15.0], [-.66, 4.55, 7.6]
ARMS = {'aR': [-.5, 0, -1.25], 'aL': [-.5, 0, 1.25], 'up': [-.16, 0, 0]}   # arms thrown out, the face stays free
GR = lambda: [PR('spider', SPN, scale=.85, yaw=52, up='split-.02')]
shot(0, 1, 'suburb', {'sam': A('shock', at=[1.75, 0, 7.6], face=-20, do=[D('tremble', -1, 1.8, fade=.01), {**D('pose', -1, 1.8), 'pose': ARMS, 'fade': .01}, D('armsup', 'split', .5), X('shock', 'split+.28'), {'do': 'turn', 'at': 'split+.2', 'to': -42, 'dur': .16}], **TEAR('split', 1.75)),
     'samb': A('terrified', at=[-1.75, 0, 7.6], face=-20, do=[D('armsup', 'split', .5), X('shock', 'split+.28'), {'do': 'turn', 'at': 'split+.2', 'to': 42, 'dur': .16}], **TEAR('split', -1.75, True))},
     {'raw': {'from': {'pos': H0, 'look': H0L, 'fov': 42}, 'to': {'pos': [0, 4.7, 20.0], 'look': [0, 3.9, 7.6], 'fov': 42}, 'S': 5}, 'ease': 'in'},
     [SF('people_scream', 0, 1.1), SF('gasp_hit', 0, .8), SF('boom_low', 0, .5), SH(.1, 0, .35), SF('rubber', 'split-.3', 1.7), *POPS('split', 1.25), SH(.2, 'split', .3), {'flash': True, 'at': 'split', 'dur': .12, 'sfx': False}, SF('boing', 'split+.14', .6)], props=GR(), dof=0)
DBL = lambda **k: {'list': [[x, 0 and z or z, y, 'copy'] for x, z, y in [HPOS[0], HPOS[2], HPOS[4], HPOS[3], HPOS[5], HPOS[7], HPOS[6]]], **k}
shot(2, 3, 'suburb', {'sam': A('scream', at=[1.75, 0, 7.6], face=-10, do=[D('panic', 0, 3)])},
     {'raw': {'from': {'pos': [0, 5.2, 20.6], 'look': [0, 3.9, 7.6], 'fov': 42}, 'to': {'pos': [0, 8.2, 28.5], 'look': [0, 2.7, 5.2], 'fov': 42}, 'S': 14}, 'ease': 'inout'},
     [SF('people_scream', 0, 1.2), *POPS('in+.25', 1.1), SH(.16, 'in+.25', .25), *POPS('scared', 1.3), SH(.2, 'scared', .3), SF('people_scream2', 'scared', 1.1)], dof=0, crowd=DBL(expr='scream', count=[[-5, 1], ['in+.25', 3], ['scared', 7]], splitDur=.2, do=[D('panic', 0, 5)]))
# --------------------------------------------------------------- the rule: only one may stay
VAC = lambda at, on=-5, **k: PR('vacuum', at, on=on, **k)
shot(4, 4, 'plaza', {'sam': A('worried', at=[1.9, 0, 9], face=172), 'samb': A('worried', at=[-1.9, 0, 9], face=188)}, RAW([.8, 2.4, 24], [0, 8.6, -8], [.4, 2.4, 22], f=60, S=18), [SF('clock_big', 0, 1.3), SF('bell_tower', 'midnight', .65), SF('boom_low', 'midnight', .3), SH(.1, 'midnight', .4)], mood='night', props=[TWR], crowd=CR(grid(12, 3, 0, 6, 2.9, yaw=180, seed=4), 'worried'))
FLY = lambda at, x, z, t, face=0: A('scream', at=[6.2 if x > -1 else -6.2, .5, 16], face=face, do=[D('panic', 0, 5), {'do': 'fly', 'at': t, 'to': [-1.1, 2.0, 1.2], 'dur': .7, 'face': 0}, D('hide', t + .68, .1)], shrink=[t + .36, .34])
shot(5, 7, 'plaza', {'sam': A('shock', at=[2.75, 0, 9.5], face=-8, do=[D('tremble', 0, 5, fade=.01), {**D('pose', 0, 5), 'pose': {**ARMS, 'aR': [-.1, 0, -.04]}, 'fade': .05}]), 'samb': FLY(0, -2.2, 12, .05), 'samc': FLY(0, .4, 13, .42), 'samd': FLY(0, -3.0, 11, .78), 'same': FLY(0, -.6, 13.6, 1.05)}, RAW([-.2, 4.6, 25.5], [-.2, 4.2, 0], [0, 4.5, 24], f=47, S=14), [SF('vacuum_run', 0, .8), SF('whoosh', .05, .9), SF('pop_small', .6, 1), SF('whoosh', .38, .9), SF('pop_small', .95, 1), SF('whoosh', .72, .8), SF('whoosh', 1.0, .7), SF('panic_squeak', .2, .5)], mood='lamp', props=[VAC([-1.1, 0, 0], thin=.6)], dof=0)
# --------------------------------------------------------------- side quest: a hundred of me (wave number 1)
WV = lambda at, dur=1.0, **k: D('wave', at, dur, fade=.12, **k)
Q1 = [2.3, 7.4]
L1 = grid(46, 6, 0, 10, 2.55, 2.5, seed=7, skip=[[*Q1, 1.9], [Q1[0], 10, 1.25]])
W1 = lambda at, dur: {'sam': A('smile', at=[Q1[0], 0, Q1[1]], do=[WV(at, dur)])}
C1 = lambda: CR(L1, 'smile', [D('look', 0, 9, yaw=.25)])
shot(8, 11, 'plaza', W1('are+.1', 1.0), RAW([0, 6.2, 24], [0, 4.4, 9], [0, 11.5, 31], [0, 2.4, 4], f=46, S=20, ease='inout'), [SF('pop', 0, .7), SF('pop_small', .1, .8), SF('pop_small', .2, .8), SF('pop_small', .3, .8), SF('crowd_gasp', 'me', .5), SF('whoosh_long', 'are', .5)], dof=0, crowd={**C1(), 'count': [[-5, 4], [0, 12], [.16, 26], [.34, 46]], 'splitDur': .16})
shot(12, 14, 'plaza', {'sam': A('smile', at=[Q1[0], 0, Q1[1]], do=[D('look', 0, 9, yaw=.25)])}, RAW([-3.5, 6.4, 24.5], [-2.2, 3.2, 7], [3.5, 6.0, 23], [2.0, 3.2, 6], f=42, S=16, ease='inout'), [SF('tick', i * .2, 1.1) for i in range(8)] + [SF('night_hit', 'find', .5)], dof=0, crowd=C1())
# --------------------------------------------------------------- it happens to everybody
GY = lambda x, **k: A('calm', at=[x, .3, 3.6], do=[X('terrified', 'wasp-.25'), D('scared', 'wasp-.25', .5), X('shock', 'wasp+.35')], **k)
shot(15, 16, 'suburb', {'gary': GY(1.6, **TEAR('wasp+.05', 1.6)), 'garyb': GY(-1.6, **TEAR('wasp+.05', -1.6, True))}, RAW([.3, 4.4, 15.4], [0, 4.4, 3.6], [0, 4.2, 18.4], f=40, S=8), [SF('bee_pass', .05, 1.25), SF('bee', .45, .7), *POPS('wasp+.05', 1.1), SH(.14, 'wasp+.05', .25), SF('gasp_m', 'wasp+.15', .7)], props=[PR('wasp', [0, 0, 0], scale=1.15, path=[[0, -3.6, 5.6, 6.5], ['saw', -.1, 4.3, 4.45], ['wasp+.05', 0, 4.15, 4.35], ['wasp+.5', 3.8, 7.8, 5]])])
GOAL = [5.0, 0, 6.0]
shot(17, 18, 'park', {'gary': A('determined', at=[-2.5, 0, 8.6], face=70, do=[D('kick', 'plays-.05', .45, sfx='ball_kick1')]), 'garyb': A('determined', at=[2.5, 0, 8.6], face=-70, do=[D('kick', 'soccer-.1', .45, sfx='ball_kick2')])}, RAW([0, 4.0, 24.5], [0, 2.8, 8], [0, 3.9, 23], f=44, S=14), [SF('whistle', 0, .45), SF('ball_bounce', 'soccer-.14', .5)], props=[PR('ball', [-1.5, 0, 9.6], color='#ffffff', move={'at': 'plays+.14', 'to': [1.5, 0, 9.6], 'dur': .42}, spin=14)])
shot(19, 19, 'park', {'gary': A('happy', at=[-2.4, 0, 7.4], face=20, do=[D('cheer', .35, 2)]), 'garyb': A('sad', at=[2.5, 0, 8.4], face=-18, do=[D('facepalm', .35, 2)])}, RAW([0, 3.9, 21.5], [0, 3.6, 8], [0, 3.9, 20], f=42, S=10), [SF('ball_kick3', .06, 1.3), SF('bonk', .24, .5), SF('cheer', .3, .5)], props=[PR('ball', [-1.2, 0, 9.0], color='#ffffff', move={'at': .08, 'to': [2.5, 4.4, 9.4], 'dur': .18}, spin=14)])
TS = lambda x, f, **k: A('shock', at=[x, 0, 4], face=f, **k)
shot(20, 21, 'classroom', {'teacher': TS(1.7, -8, do=[D('panic', 'lost', 3), X('terrified', 'tests')], **TEAR('tests', 1.7)), 'teacherb': TS(-1.7, 8, do=[D('panic', 'lost', 3), X('terrified', 'tests')], **TEAR('tests', -1.7, True))}, RAW([.2, 4.3, 12.2], [0, 4.1, 4], [0, 4.2, 14.2], f=54, S=9), [SF('gasp_f', 'lost-.1', .8), *POPS('tests', 1.1), SH(.12, 'tests', .25)], props=[PR('table', [0, 0, 7.2], scale=.9)])
shot(22, 23, 'classroom', {'teacher': A('confused', at=[2.0, 0, 3.2], face=-30, do=[D('crouch', 0, 3), D('look', 0, 3, yaw=.6, down=.3)]), 'teacherb': A('confused', at=[-1.9, 0, 2.4], face=150, do=[D('reach', 0, 3, both=True)])}, RAW([.2, 4.5, 15.2], [0, 3.5, 3], [0, 4.3, 14.2], f=54, S=9), [SF('paper', 0, 2.6), SF('paper_slide', .55, 2.6), {'icon': 'question', 'pos': [.7, .3], 'at': 'teachers', 'dur': .8}, SF('boop', 'teachers', .4)], props=[PR('table', [0, 0, 7.2], scale=.9), *[PR('paper', [x, .2, z], yaw=y) for x, z, y in ((-1.2, 7.6, 20), (1.6, 8.0, -30))]])
GC = lambda e, **k: {'gran': A(e, at=[-.95, .3, 3.4], face=14, **k)}
shot(24, 25, 'suburb', GC('calm', do=[D('look', 0, 4, yaw=.25)]), RAW([.4, 4.2, 17.6], [.2, 4.2, 3.6], [.4, 4.2, 15.8], f=40, S=8), [SF('whoosh', 0, .6), SF('boing', .42, .7), SF('tick', 'never', 1)], props=[PR('spider', [1.25, 4.5, 4.4], scale=1.25, fall=[7, 0, .45], yaw=-25)])
shot(26, 27, 'suburb', GC('sus', do=[D('look', 0, 4, yaw=.25), X('smirk', 'grandma+.1')]), RAW([.4, 4.3, 15.2], [.35, 4.4, 3.6], [.4, 4.3, 14.6], f=42, S=7), [SF('panic_squeak', 'scares', .9), SF('whoosh', 'grandma-.05', .9), SF('wing_flap', 'scares', .4)], props=[PR('spider', [1.25, 4.5, 4.4], scale=1.25, scared='scares-.1', up='grandma', yaw=-25)])
# --------------------------------------------------------------- Sam, Mia and the band-aid (fair play: the right side of the picture)
shot(28, 30, 'suburb', {'sam': A('smirk', spot='sidewalk', do=[D('handsonhips', 0, 4), X('proud', 'never')])}, C('sam', 'medium', 'push', side=4, angle='low'), [SF('pop', 0, .5), SF('boing', 'scared', .5)])
shot(31, 33, 'suburb', {'sam': A('proud', at=[-1.5, 0, 7.2], face=14, do=[D('point', 'told', 3, dir='up')]), 'mia': A('sus', at=[1.5, 0, 7.8], face=-22, scale=.78, do=[D('armscross', 'sister-.3', 3)])}, RAW([.3, 3.9, 20.2], [0, 3.8, 7], [.2, 3.9, 18.8], f=42, S=9), [SF('boop', 'sister', .5)])
shot(34, 37, 'suburb', {'sam': A('grin', at=[0, 0, 7.6], face=-20, blink=False, do=[POSE(aR=[-2.35, .1, -.35], at='band-aid-.1', fade=.15)])}, RAW([.2, 4.6, 13.6], [.1, 4.55, 7.6], [.35, 4.75, 11.2], [.25, 4.55, 7.6], f=40, S=4), [SF('sparkle', 'band-aid', .9), SF('ding', 'cool', .5), {**ST('arrow', 'band-aid+.05', [.7, .4], .2, dir=315), 'sfx': False}])
NS = lambda **k: [PR('spider', [0, 4.4, 8.5], scale=.4, fall=[4, 0, .95], **k)]
shot(38, 40, 'suburb', {'sam': A('smirk', at=[0, 0, 7.6], do=[X('crosseyed', 'landed-.05'), X('terrified', 'nose+.2'), D('tremble', 'nose-.1', 2)])}, RAW([.5, 4.9, 16.4], [0, 4.9, 7.6], [.35, 4.75, 13.4], [0, 4.62, 7.6], f=42, S=5), [SF('whisper', 0, .4), SF('squeak', .4, .5), SF('boing', 'landed', .8), SF('heartbeats', 'on', .9), SF('inhale', 'nose+.1', .8)], props=NS(), sfxmute=False)
T2 = lambda e, **k: {'sam': A(e, at=[1.75, 0, 7.6], face=0, **k)}
shot(41, 42, 'suburb', {'sam': A('terrified', at=[1.75, 0, 7.6], do=[D('armsup', 0, .5), X('shock', .45)], **TEAR(.02, 1.75)), 'samb': A('terrified', at=[-1.75, 0, 7.6], do=[D('armsup', 0, .5), X('shock', .45)], **TEAR(.02, -1.75, True))}, RAW([0, 4.7, 17], [0, 4.0, 7.6], [0, 4.6, 20], f=42, S=10), [*POPS(.02, 1.1), SH(.2, .02, .3), {'flash': True, 'at': 0, 'dur': .12, 'sfx': False}, SF('boing', .2, .5)])
shot(43, 44, 'suburb', {'sam': A('sus', at=[1.75, 0, 7.6], face=-80, do=[X('shock', 'other')]), 'samb': A('sus', at=[-1.75, 0, 7.6], face=80, do=[X('shock', 'other')])}, RAW([0, 4.5, 18.4], [0, 4.4, 7.6], [0, 4.5, 15.8], f=40, S=7), [SF('tick', 0, 1.2), SF('tick', .3, 1.2), SF('tick', .6, 1.2)])
shot(45, 45, 'suburb', {'sam': A('scream', at=[1.75, 0, 7.6], face=-62, do=[D('panic', 0, 3)]), 'samb': A('scream', at=[-1.75, 0, 7.6], face=62, do=[D('panic', 0, 3)])}, RAW([0, 4.4, 16.6], [0, 4.3, 7.6], [0, 4.4, 15.6], f=42, S=7), [SF('people_scream', 0, 1.5), SF('panic_squeak', .1, .5), SH(.12, 0, .7)])
DB = lambda c, **k: CR([[x, z, y, 'copy'] for x, z, y in [HPOS[0], HPOS[2], HPOS[4], HPOS[3], HPOS[5], HPOS[7], HPOS[6]]], 'scream', [D('panic', 0, 5)], count=c, splitDur=.2, **k)
shot(46, 47, 'suburb', {'sam': A('scream', at=[1.75, 0, 7.6], face=-8, do=[D('panic', 0, 3)])}, RAW([0, 5.0, 20], [0, 3.9, 7], [0, 6.0, 23.5], [0, 3.4, 6], f=42, S=12), [*POPS(.02, 1.2), SH(.16, .02, .25), SF('people_scream2', .15, .8)], crowd=DB([[-5, 1], [.02, 3]]))
shot(48, 49, 'suburb', {'sam': A('scream', at=[1.75, 0, 7.6], face=-8, do=[D('panic', 0, 3)])}, RAW([0, 6.4, 24], [0, 3.3, 6], [0, 8.2, 28.5], [0, 2.7, 5.2], f=42, S=14), [*POPS(.02, 1.35), SH(.2, .02, .3), SF('people_scream', .15, .9)], crowd=DB([[-5, 3], [.02, 7]]))
# --------------------------------------------------------------- a hundred Sams eat the town empty (wave number 2)
QT = [1.2, 9.4]
shot(50, 52, 'suburb', {'sam': A('surprised', at=[QT[0], 0, QT[1]], face=10)}, RAW([-4, 5, 29], [-1, 3.8, 6], [3, 12.5, 36], [0, 2.6, 4], f=48, S=20, ease='inout'), [SF('pop_small', i * .09, .9) for i in range(8)] + [SF('crowd_gasp', 'hundred', .5), SF('whoosh_long', 0, .5)], dof=0, crowd=CR(grid(48, 6, 0, 13.5, 2.6, 2.4, seed=12, skip=[[*QT, 1.9]]), 'grin', [D('look', 0, 9, yaw=-.3)], count=[[-5, 8], [.1, 20], [.35, 34], [.62, 48]], splitDur=.18))
Q2 = [-2.3, 5.6]
L2 = grid(22, 3, 0, 8.6, 2.9, 3.0, seed=21, skip=[[*Q2, 1.7], [Q2[0], 8.6, 1.4]])
PZ = [PR('wholepizza', [-1.9, 2.35, 13.2], scale=.85), PR('wholepizza', [1.9, 2.35, 13.2], scale=.85), PR('table', [-1.9, 0, 13.2], scale=.8), PR('table', [1.9, 0, 13.2], scale=.8), PR('pizzabox', [-5.4, 0, 12.4], n=9, seed=2), PR('pizzabox', [5.4, 0, 12.0], n=12, seed=5), PR('pizzabox', [0, 0, 11.6], n=5, seed=8)]
W2 = lambda at, dur: {'sam': A('grin', at=[Q2[0], 0, Q2[1]], do=[WV(at, dur)])}
PC = dict(f=44, S=16)
shot(53, 54, 'park', W2('pizza-.05', 1.0), RAW([0, 7.8, 27], [0, 3.0, 8], [0, 7.2, 25.5], **PC), [SF('bite1', 0, 1.4), SF('crunch', .2, 1.7), SF('bite2', .45, 1.4), SF('slurp', .8, .8), SF('bite1', 1.05, 1.3), SF('burp', 1.42, .6)], dof=0, props=PZ, crowd=CR(L2, 'grin', [D('eat', 0, 9)]))
# --------------------------------------------------------------- the mayor and the giant vacuum
VM = lambda on=None, **k: PR('vacuum', [-1.0, 0, 0], on=on, yaw=8, **k)
shot(55, 58, 'plaza', {'mayor': A('determined', at=[3.5, 0, 6.5], face=-25, do=[D('point', 'giant', 3, dir='right')])}, RAW([1.5, 3.2, 21], [.6, 3.8, 2], [.3, 4.6, 29], [0, 4.6, 0], f=50, S=18, ease='out'), [SF('drumroll_hit', 0, .6), SF('squeak', .15, .6), SF('thud', 'giant', .9), SF('boom_low', 'giant', .5), SH(.14, 'giant', .3)], props=[PR('vacuum', [-9, 0, -1], yaw=8, move={'at': 'rolled-.2', 'to': [-1.0, 0, 0], 'dur': .95})], mood='golden', dof=0)
shot(59, 61, 'plaza', {'mayor': A('smirk', at=[1.3, 0, 8.6], face=-12, talk=['midnight', 'stays'], do=[POSE(aL=[-2.9, 0, .1], at='one-.1', fade=.14)])}, RAW([.2, 4.4, 19.6], [.3, 4.7, 7], [.3, 4.5, 17.4], f=42, S=8), [SF('clock_big', 0, .6), SF('ding', 'one', .5)], props=[VM()], mood='golden')
shot(62, 63, 'plaza', {'mayor': A('evil', at=[4.2, 0, 4.6], face=-40, talk=['rest', 'in'], do=[D('point', 'go', 3, dir='right')])}, RAW([.6, 3.6, 16], [-.2, 4.0, 0], [-.6, 3.4, 9.0], [-1, 3.2, 0], f=50, S=8, ease='in'), [SF('vacuum_start', 'go', 1.2), SF('riser', 0, .35), SH(.1, 'in', .3)], props=[VM('go', thin=.45)], mood='golden', dof=0)
# --------------------------------------------------------------- "I'm the real one!" (wave number 3)
shot(64, 66, 'plaza', {'sam': A('determined', at=[0, 0, 11], talk=['real', 'one'], do=[POSE(**ME, at=0), D('stomp', 'one', .6)])}, RAW([.4, 4.3, 20], [0, 4.5, 11], [.2, 4.4, 17.6], f=40, S=6), [SF('punch', 0, .5), SH(.08, 'one', .25)], mood='golden', crowd=CR(grid(14, 2, 0, 7, 2.7, seed=31), 'sus'))
Q3 = [2.4, 8.4]
L3 = grid(40, 5, 0, 11, 2.6, 2.5, seed=33, skip=[[*Q3, 1.8], [Q3[0], 11, 1.25]])
W3 = lambda at, dur: {'sam': A('determined', at=[Q3[0], 0, Q3[1]], do=[WV(at, dur)])}
shot(67, 71, 'plaza', W3('ninety-nine-.05', .95), RAW([0, 6.5, 26], [0, 3.4, 8], [0, 9.0, 31], [0, 2.9, 6], f=46, S=16), [SF('crowd_no', 0, 1.5), SF('crowd_angry', 'yelled', .9), SH(.12, 'am', .4)], mood='golden', dof=0, crowd=CR(L3, 'angry', [{**POSE(**ME, at=0, dur=30), 'fade': .02}, D(None, 0, 1.0, expr='shout')]))
# --------------------------------------------------------------- midnight
shot(72, 73, 'plaza', {'mia': A('shock', at=[0, 0, 11], face=180, scale=.78)}, RAW([-.9, 2.2, 22.5], [0, 8.4, -8], [0, 3.0, 17.0], [0, 11.6, -9], f=60, S=18, ease='inout'), [SF('clock_big', 0, 1.2), SF('bell_tower', 'midnight-.1', .95), SF('boom_low', 'midnight', .35), SH(.15, 'midnight', .5)], mood='night', props=[TWR], crowd=CR(grid(18, 3, 0, 6, 2.9, yaw=180, seed=41), 'worried'))
LEAN = lambda at: {**POSE(aR=[-2.2, 0, -.5], aL=[-2.2, 0, .5], at=at, up=[-.45, 0, 0], body=[-.32, 0, 0], fade=.2), 'dur': 30}
shot(74, 75, 'plaza', {'sam': A('shock', at=[2.75, 0, 10], face=-6, do=[D('tremble', 0, 5, fade=.01), {**D('pose', 0, 5), 'pose': {**ARMS, 'aR': [-.1, 0, -.04]}, 'fade': .05}]), 'samb': FLY(0, -2.4, 12, .62), 'samc': FLY(0, .2, 13, .86)}, RAW([-.4, 4.6, 27], [0, 4.4, 2], [0, 4.6, 25], f=48, S=15), [SF('vacuum_start', 'vacuum-.05', 1.5), SF('roar1', 'roared', .4), SF('vacuum_run', 'roared', .8), SF('whoosh', .72, .8), SF('whoosh', .95, .8), SH(.16, 'roared', .5)], mood='night', props=[VAC([-1.1, 0, 0], on='vacuum', thin=.6)], dof=0, crowd=CR([[-5.4, 7, 10, 'copy'], [5.4, 5.4, -8, 'copy'], [-6, 2.5, 20, 'copy'], [4.0, 1.6, -20, 'copy']], 'terrified', [D('panic', 'roared', 9)]))
# --------------------------------------------------------------- Mia
BN = [PR('bench', [0, 0, 9.2])]
MB = lambda e, **k: {'mia': A(e, at=[0, 1.22, 9.1], scale=.78, **k)}
shot(76, 77, 'plaza', {'mia': A('determined', at=[-3.6, 0, 10.6], scale=.78, do=[RUN([-1.0, 0, 9.8], -.1, .55), {'do': 'slide', 'at': 'onto-.05', 'to': [0, 1.22, 9.1], 'dur': .28, 'face': 0}, D('handsonhips', 'bench', 3)])}, RAW([.3, 4.0, 22], [-.3, 3.6, 8], [0, 3.9, 19], [0, 4.0, 8], f=44, S=10), [SF('step', 0, 1), SF('step', .2, 1), SF('thud', 'onto+.2', .45)], mood='night', props=BN, crowd=CR(grid(12, 2, 0, 4.6, 2.8, seed=51), 'terrified'))
shot(78, 80, 'plaza', MB('angry', talk=['stop', 'scared'], do=[POSE(aR=[-1.55, 0, 0], at=0, dur=.6), D('shrug', 'who', 1.2), X('worried', 'scared')]), RAW([0, 4.4, 17.6], [0, 4.5, 9], [0, 4.5, 15.2], f=40, S=6), [SH(.14, 0, .3), SF('vacuum_stop', .1, 1.5)], mood='night', props=BN, crowd=CR(grid(12, 2, 0, 4.6, 2.8, seed=51), 'worried'))
LQ = grid(38, 5, 0, 11, 2.6, 2.5, seed=61, skip=[[0, 11, 1.9]])
shot(81, 81, 'plaza', {'sam': A('nervous', at=[0, 0, 11], eyes='left')}, RAW([0, 7.0, 27.5], [0, 3.2, 8], [0, 6.8, 26.8], f=46, S=16), [SF('step', .2, .6)], mood='night', crowd=CR(LQ, 'nervous'), dof=0)
shot(82, 83, 'plaza', {'sam': A('embarrassed', at=[0, 0, 11], do=[POSE(**UP, at='raised', fade=.4)])}, RAW([.2, 5.2, 23], [-.2, 5.2, 11], [0, 5.3, 21.4], f=42, S=9), [SF('swish_soft', 'raised', 1.8), SF('tick', 'hand', .9)], mood='night', crowd=CR(LQ, 'surprised'))
shot(84, 85, 'plaza', {'sam': A('smile', at=[0, 0, 11], do=[POSE(**UP, at=-1)])}, RAW([0, 7.4, 26.5], [0, 3.6, 8], [0, 10.5, 32], [0, 3.0, 6], f=46, S=16), [SF('swish', 'all', 1.0), SF('swish', 'all+.15', .9), SF('swish', 'of', .8), SF('crowd_gasp', 'us', .4)], mood='night', dof=0, crowd=CR(LQ, 'embarrassed', [{**POSE(**UP, at='all-.05', dur=30), 'fade': .25}]))
shot(86, 87, 'plaza', MB('sad', do=[POSE(aR=[-2.9, 0, -.06], at='me', fade=.3), X('cry', 'whispered')]), RAW([.2, 4.9, 15.6], [0, 4.7, 9], [.1, 4.9, 13.8], f=38, S=5), [SF('sob', 'whispered+.1', .8)], mood='night', props=BN)
M0 = [[0, 12, 0, 'mia', .78], [-2.6, 11.4, 6, 'mia', .78], [2.6, 11.4, -6, 'mia', .78], [0, 9.2, 0, 'mia', .78]]
shot(88, 91, 'plaza', None, RAW([0, 4.0, 22], [0, 2.9, 11], [0, 4.6, 25], [0, 2.8, 10], f=42, S=11), [*POPS(.02, 1.1), *POPS('pop:1' if False else 1.36, 1.1), SH(.1, .02, .2), SH(.1, 1.36, .2), SF('giggle', .5, .6)], mood='night', crowd=CR([[-1.5, 12, 6, 'mia', .8], [1.5, 12, -6, 'mia', .8], [-3.0, 9.4, 6, 'mia', .8], [3.0, 9.4, -6, 'mia', .8]], 'surprised', count=[[-5, 1], [.02, 2], [1.36, 4]], splitDur=.22))
LM = [m for m in grid(64, 7, 0, 12.5, 2.3, 2.1, seed=71)]
for i, m in enumerate(LM): m[3], m[4] = ('mia', .78) if i % 2 == 0 else ('copy', 1)
LM.sort(key=lambda m: m[3] == 'mia')   # the Sams are there first, then the Mias pop in between
NC = sum(m[3] == 'copy' for m in LM)
shot(92, 93, 'plaza', None, RAW([0, 7.5, 28], [0, 3.0, 8], [0, 12.0, 34], [0, 2.2, 6], f=46, S=16, ease='out'), [*POPS(.02, 1.3), SH(.18, .02, .3), *[SF('pop_small', .1 + .07 * i, 1) for i in range(6)], SF('giggle', .5, .6)], mood='night', dof=0, crowd=CR(LM, 'surprised', [D(None, 'hundred', 9, expr='happy')], count=[[-5, NC], [.02, NC + 8], [.14, NC + 18], [.28, len(LM)]], splitDur=.16))
HUGP = []
r_ = random.Random(5)
for j in range(4):
    for i in range(-2 - (j > 1), 3 + (j > 1)):
        x = i * 4.0 + (j % 2) * 2.0; z = 8.2 - j * 3.4
        if j == 0 and i == 0: continue
        HUGP += [[x - .62, z, 84, 'copy', 1], [x + .72, z + .2, -84, 'mia', .78]]
HG = {'aL': [-1.45, -.45, 0], 'aR': [-1.45, .45, 0], 'up': [.12, 0, 0]}
shot(94, 95, 'plaza', {'sam': A('touched', at=[-.66, 0, 8.4], face=80, do=[{**D('pose', 'hugged-.1', 20), 'pose': HG, 'fade': .2}]), 'mia': A('happy', at=[.74, 0, 8.6], face=-80, scale=.8, do=[{**D('pose', 'mia', 20), 'pose': HG, 'fade': .2}])}, RAW([.3, 4.4, 22], [0, 3.7, 8], [.2, 5.6, 25], [0, 3.4, 7], f=42, S=10), [SF('harp_up', 'hugged-.1', .7), {'icon': 'heart', 'pos': [.5, .2], 'at': 'hugged', 'dur': .9}, SF('pop_small', 'hugged', .5)], mood='night', crowd=CR(HUGP, 'happy', [{'do': 'pose', 'at': 0, 'dur': 30, 'pose': HG, 'fade': .05}]))
# --------------------------------------------------------------- nobody is scared: back into one
LB = grid(40, 5, 0, 11, 2.6, 2.5, seed=81, skip=[[0, 11, 1.9]])
DAWN = 'golden'
shot(96, 98, 'plaza', {'sam': A('surprised', at=[0, 0, 11], do=[X('smile', 'nobody'), X('happy', 'scared'), D('cheer', 'scared', 2)])}, RAW([0, 6.4, 26], [0, 3.6, 8], [0, 11.5, 33], [0, 2.8, 6], f=46, S=18, ease='inout'), [SF('harp_up', 0, .5), SF('sparkle', 'anymore', .5)], mood=DAWN, dof=0, crowd=CR(LB, 'surprised', [D(None, 'nobody', 9, expr='happy'), D('cheer', 'scared', 3)]))
shot(99, 100, 'plaza', {'sam': A('grin', at=[0, 0, 11])}, RAW([0, 15.5, 33], [0, 1.8, 6.2], [0, 14.5, 31.5], f=46, S=18), [*POPS(.02, 1.2), *[SF('pop_small', .1 + .06 * i, 1) for i in range(5)], SH(.1, .02, .2)], mood=DAWN, dof=0, crowd=CR(LB, 'happy', count=[[-5, 40], [.04, 22]], splitDur=.3))
shot(101, 102, 'plaza', {'sam': A('grin', at=[0, 0, 11])}, RAW([0, 13.5, 30.5], [0, 2.0, 7], [0, 11.5, 28], f=46, S=18), [*POPS(.02, 1.2), *[SF('pop_small', .1 + .06 * i, 1) for i in range(4)], SH(.1, .02, .2)], mood=DAWN, dof=0, crowd=CR(LB, 'happy', count=[[-5, 22], [.04, 9]], splitDur=.3))
shot(103, 105, 'plaza', {'sam': A('surprised', at=[0, 0, 11], do=[X('touched', 'just')])}, RAW([0, 9.5, 26], [0, 2.6, 9], [0, 4.6, 19.5], [0, 4.1, 11], f=42, S=10, ease='out'), [*POPS(.02, 1.3), SH(.14, .02, .25), SF('whoosh', .05, .6)], mood=DAWN, crowd=CR(LB, 'happy', count=[[-5, 9], [.04, 0]], splitDur=.34))
HOLDH = lambda e, **k: {'sam': A(e, at=[-1.35, 0, 9], face=4, do=[POSE(aL=[-.1, 0, .1], at=-1), *k.get('ds', [])]), 'mia': A(e, at=[1.45, 0, 9.1], face=-8, scale=.8, do=[POSE(aR=[-.12, 0, -.05], at=-1)])}
shot(106, 108, 'plaza', HOLDH('touched'), RAW([.3, 3.9, 21], [0, 3.6, 9], [.2, 3.8, 18.6], f=40, S=8), [SF('sparkle', 'holding', 1.0), {'icon': 'heart', 'pos': [.5, .22], 'at': 'hand', 'dur': .8}], mood=DAWN)
# --------------------------------------------------------------- the solution
shot(109, 111, 'suburb', {'sam': A('smirk', at=[0, 0, 7.6], eyes='front', do=[D('point', 'find', 2)])}, RAW([-.4, 4.6, 15.4], [0, 4.55, 7.6], [-.2, 4.7, 13.2], f=40, S=5), [SF('boop', 'find', .6), SF('day_chime', 0, .35)])
REV = lambda e='calm', **k: {'sam': A(e, at=[1.62, 0, 7.6], eyes='front', blink=False, **k), 'samb': A(e, at=[-1.62, 0, 7.6], eyes='front', blink=False, **k)}
shot(112, 113, 'suburb', REV(), RAW([0, 4.7, 24.2], [0, 4.4, 7.6], [0, 4.7, 22.8], f=36, S=9), [SF('pop', 0, .7), SF('swish', 'mirrors', .7), {'punch': .06, 'at': 'mirrors', 'dur': .25, 'sfx': False}])
ZM = lambda q: RAW([q[0] - .4, 10.8, q[1] + 12.5], [q[0] - .2, 4.9, q[1]], [q[0] - .3, 10.0, q[1] + 10.5], f=36, S=6)
ARW = lambda x, y, d, at: {**ST('arrow', at, [x, y], .2, dir=d), 'sfx': False}
shot(114, 116, 'suburb', REV(), RAW([0, 4.8, 21.8], [0, 4.5, 7.6], [0, 4.8, 21.2], f=36, S=8), [ARW(.1, .55, 90, 'band-aid'), SF('ding', 'band-aid', .5), {**ST('cross', 'wrong', [.18, .25], .2), 'sfx': False}, SF('buzzer', 'wrong', .5), ARW(.9, .55, 90, 'cheek'), ST('check', 'cheek', [.82, .25], .2), SF('ding', 'cheek', .7)])
shot(117, 117, 'plaza', {'sam': A('smile', at=[Q1[0], 0, Q1[1]], do=[WV(-1, 9)])}, ZM(Q1), [SF('camera', 0, 1.8), ARW(.5, .17, 270, .02)], crowd=C1(), **{'in': 'glitch'})
shot(118, 118, 'park', {'sam': A('grin', at=[Q2[0], 0, Q2[1]], do=[WV(-1, 9)])}, ZM(Q2), [SF('camera', 0, 1.8), ARW(.5, .17, 270, .02)], props=PZ, crowd=CR(L2, 'grin'), **{'in': 'glitch'})
shot(119, 119, 'plaza', {'sam': A('determined', at=[Q3[0], 0, Q3[1]], do=[WV(-1, 9)])}, ZM(Q3), [SF('camera', 0, 1.8), ARW(.5, .17, 270, .02), SF('ding', 'times', .5)], mood='golden', crowd=CR(L3, 'angry', [{**POSE(**ME, at=-1, dur=30), 'fade': .02}]), **{'in': 'glitch'})
# --------------------------------------------------------------- Grandma comes home
BX = [PR('pizzabox', [x, y, z], n=n, seed=i, scale=s) for i, (x, y, z, n, s) in enumerate([(-5.4, 0, 1, 15, 1), (-6.2, 0, 3.6, 9, 1), (-3.2, 0, -3.2, 12, 1), (4.9, 0, -3.4, 17, 1), (-.9, 2.72, 1, 6, .9), (2.2, 0, -3.6, 8, 1), (6.3, 0, .2, 11, 1), (-7.2, 0, -2.2, 18, 1), (5.6, 2.8, -6, 7, .8), (-2, 2.8, -6, 6, .8)])]
shot(120, 121, 'kitchen', {'gran': A('smile', at=[5.4, 0, 4.6], face=-60, do=[{'do': 'walk', 'at': -.2, 'to': [2.4, 0, 2.6], 'dur': 1.4, 'face': -10}])}, RAW([1.6, 4.5, 15.5], [2.6, 3.9, 2], [1.4, 4.5, 14.5], f=44, S=9), [SF('door_creak', 0, .9), SF('door_shut', .95, 1.3), SF('step', .3, .8), SF('step', .6, .8)], props=BX)
shot(122, 123, 'kitchen', {'gran': A('smile', at=[1.6, 0, 3.4], face=-8, do=[X('shock', 'kitchen-.05'), D('gasp', 'kitchen-.05', .8)])}, RAW([.2, 5.0, 18], [.6, 3.7, 1], [.3, 4.8, 15.8], f=46, S=11), [SF('thud', 'saw', .6), SF('gasp_f', 'kitchen', .9), SF('box_open', 'kitchen+.1', .6)], props=BX)
G2 = lambda x, c=False, **k: A('terrified', at=[x, 0, 3.0], do=[D('armsup', 0, .6), X('furious', 'grandmas-.1'), D('handsonhips', 'grandmas-.1', 3)], **TEAR(.02, x, c), **k)
shot(124, 125, 'kitchen', {'gran': G2(1.8), 'granb': G2(-1.8, True)}, RAW([0, 4.9, 15], [0, 4.1, 3], [0, 4.8, 17.5], f=44, S=10), [*POPS(.02, 1.35), SH(.2, .02, .3), {'flash': True, 'at': 0, 'dur': .12, 'sfx': False}, SF('grr', 'grandmas', .6)], props=BX)
shot(126, 128, 'suburb', {'gran': A('furious', at=[4.6, 0, 4.0], face=-40, do=[{'do': 'walk', 'at': -.3, 'to': [1.9, 0, 2.6], 'dur': 1.7}]), 'granb': A('furious', at=[-5.4, 0, 2.6], face=40, do=[{'do': 'walk', 'at': -.3, 'to': [-2.6, 0, 1.6], 'dur': 1.7}]), 'sam': A('nervous', at=[.4, 0, 11.4], face=0, do=[{'do': 'pose', 'at': 0, 'dur': 20, 'pose': {'hipY': 1.1, 'lL': -1.3, 'lR': .2, 'up': [.15, 0, 0]}, 'fade': .01}])}, RAW([-.3, 4.2, 23], [0, 3.6, 7], [-.2, 4.1, 21], f=42, S=12), [SF('step', .1 + .3 * i, .9) for i in range(4)] + [SF('grr', 'looking', .4), SF('heartbeats', .1, .5)], props=[PR('pizzabox', [-2.2, 0, 10.6], n=13, seed=4), PR('pizzabox', [3.0, 0, 10.9], n=10, seed=6)])
shot(129, 130, 'suburb', {'sam': A('nervous', at=[0, 0, 7.6], eyes='left', do=[X('grin', 'me'), X('shock', 'because'), D('tremble', 'because', 2, fade=.06), {**D('pose', 'because', 2), 'pose': ARMS, 'fade': .08}, {'do': 'turn', 'at': 'because-.02', 'to': -20, 'dur': .1}])}, RAW([-.1, 4.7, 15.0], [0, 4.62, 7.6], H0, H0L, f=42, S=5, ease='inout'), [SF('whisper', 0, .35), SF('boing', 'because', .35), SF('riser', 'for', .45)], props=[PR('spider', SPN, scale=.85, yaw=52, fall=[6, 'me', .5])], dof=0)
for s in shots:
    if 'del_' in s: s['del'] = s.pop('del_')
    s.pop('sfxmute', None)
    if 73 < s['c'][0] < 96 and s.get('mood') == 'night': s['mood'] = 'lamp'
PULL = {43: 1.3, 45: 1.3, 46: 1.08, 19: 1.3, 88: 1.15, 106: 1.12, 31: 1.08}
EXPO = {5: 1.3, 74: 1.3, 72: 1.3, 4: 1.3}
for c in (76, 78, 81, 82, 84, 86, 88, 92, 94): EXPO[c] = 1.3
for s in shots:
    c = s['c'][0]; k = PULL.get(c); r = (s.get('camera') or {}).get('raw')
    if k and r:
        for e in ('from', 'to'): r[e]['pos'] = [round(l + (p - l) * k, 3) for p, l in zip(r[e]['pos'], r[e]['look'])]
        r['S'] *= k
    if c in EXPO: s['exposure'] = EXPO[c]
    if s['set'] == 'suburb': s['hide'] = [7, 8, 9, 10, 11]
    if c in (15, 20, 41, 112, 114, 124):   # the copy stands a little behind, so the overlapping hands do not flicker
        for n in ('samb', 'garyb', 'teacherb', 'granb'):
            if n in s['cast']: s['cast'][n]['at'][2] = round(s['cast'][n]['at'][2] - .17, 2)
M_ = lambda at, mood, gain=1, cut=True: {'at': at, 'mood': mood, 'gain': gain, 'cut': cut}
story = {'title': "In This Town You Split In Two When You're Scared", 'fps': 30, 'width': 720, 'height': 1280, 'tail': 0, 'style': {'caption': {'preset': 'bold'}},
  'cast': {'sam': SAM, **{k: COPY for k in ('samb', 'samc', 'samd', 'same', 'copy')}, 'mia': MIA, 'gary': GARY, 'garyb': GARY, 'mayor': MAYOR, 'gran': GRAN, 'granb': GRAN, 'teacher': TEACH, 'teacherb': TEACH},
  'music': [M_('c0', 'tension', 1.2), M_('c4', 'spooky', 1.1), M_('c8', 'mystery', 1), M_('c15', 'funny', 1, True), M_('c28', 'happy', .9, False), M_('c38', 'mystery', .2), M_('c41', 'chase', 1, True), M_('c53', 'funny', 1, False), M_('c55', 'spooky', 1, True), M_('c64', 'chase', 1, False), M_('c72', 'tension', 1.1, True), M_('c76', 'tension', .8, False), M_('c81', 'mystery', .05), M_('c86', 'sad', 1, True), M_('c92', 'wonder', 1, True), M_('c109', 'funny', .9, True), M_('c120', 'happy', .8, False), M_('c124', 'chase', 1, True), M_('c129', 'tension', 1.1, True)],
  'shots': shots}
json.dump(story, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'story.json'), 'w'), indent=1)
N = 131; print(len(shots), 'shots'); n = [i for s in shots for i in range(s['c'][0], s['c'][1] + 1)]; assert n == list(range(N)), [(a, b) for a, b in zip(n, range(N)) if a != b][:3]
