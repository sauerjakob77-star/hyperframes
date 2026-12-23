"""Writes story.json for "Secrets Make You Bigger"."""
import json, os
shots = []
def shot(a, b, set_, cast=None, cam=None, fx=None, **k):
    s = {'c': [a, b], 'set': set_}
    if set_ == 'plaza': s['setOpts'] = {'open': True}
    if set_ in ('suburb', 'school', 'plaza', 'park'): s['extras'] = {'walkers': 0}
    if set_ in ('kitchen', 'bedroom'): s['exposure'] = .78
    if set_ == 'classroom': s['exposure'] = .85
    if cast: s['cast'] = cast
    s['camera'] = cam or {}
    if fx: s['fx'] = fx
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
def SF(n, at=0, gain=1): return {'sfx': n, 'at': at, 'gain': gain}
def PR(t, at, **k): return {'type': t, 'at': at, **k}



POSE = lambda aR=None, aL=None, at=0, dur=20, fade=.01, **k: D('pose', at, dur, fade=fade, pose={**({'aR': aR} if aR else {}), **({'aL': aL} if aL else {}), **k})
CR = lambda n=21, z=0, **k: {'crowd': {'n': n, 'rows': max(1, n // 7), 'center': [0, 0, z], 'yaw': 0, 'spacing': 2.8, **k}}
HANGERS = POSE([-.25, 0, -1.9], [-.25, 0, 1.9])            # arms spread, hanging in the sling
TILES = ['#b5482f', '#8e3524', '#d8c7a8']
BRICK = ['#a8452f', '#7d2f20', '#f4f4f4']
CEIL = ['#f4f2ec', '#d8d4c8', '#b9ab92']
BIRD = lambda **k: {'on': 'shoulder', **k}
NB = {'househat': True}
# ---------------------------------------------------------------- the hook: a giant teacher bursts out of the school roof from frame 0
shot(0, 3, 'school', {'teacher': A('terrified', at=[0, -4.5, -15.4], scale=4.6, do=[D('fly', -.65, .8, to=[0, 1.4, -15.4], face='front'), D('fly', 'taller-0.1', .55, to=[0, 4.6, -15.4], face='front'), POSE([-.3, 0, -2.3], [-.3, 0, 2.3]), {'eyes': 'left', 'at': 1.2}, {'eyes': 'right', 'at': 1.9}])},
     RAW([5, 6.0, 20], [0, 22.6, -15], [1.5, 5.0, 18], [0, 24, -15], f=56, S=26), [SF('roof_break', 0, .75), SF('impact', 0, .35), {'shake': .16, 'at': 0, 'dur': .5, 'sfx': False}, SF('rubble_fall', 'taller-0.1', .6), {'shake': .1, 'at': 'taller', 'sfx': False}],
     props=[PR('rubble', [0, 17.6, -15.4], r=5.4, at0=-.5, colors=BRICK, n=80, size=1.6, v=1.25, floor=-17.5, dust=False), PR('rubble', [0, 17.6, -15.4], r=5.2, at0='taller-0.1', colors=BRICK, n=40, size=1.5, ring=False, floor=-17.5, seed=8)],
     extras={'walkers': 0, 'crowd': {'n': 9, 'rows': 2, 'center': [0, 0, 2], 'yaw': 180, 'spacing': 3.4, 'expr': 'shock', 'do': [{'do': 'panic', 'at': 0, 'dur': 5}]}})
shot(4, 7, 'mountain', {'g1': A('sad', at=[-22, -4, -100], scale=15, face=6), 'g2': A('cry', at=[21, -8, -100], scale=15, face=-6)},
     RAW([4, 9, 74], [0, 36, -70], [1, 8, 62], [0, 35, -70], f=54, S=70), [SF('chain_lock', .5, .9), SF('lock_heavy', 'lock', 1.5), SF('impact', 'lock', .5), {'shake': .12, 'at': 'lock', 'sfx': False}],
     props=[PR('chains', [0, 32, -33], snap='lock', w=84, h=34)])
shot(8, 9, 'classroom', {'teacher': A('worried', at=[0, 0, -2.4], grow=[['teacher', 1.37, .85]], do=[X('shock', 'hit'), D('stomp', 0, .4), POSE([-2.9, 0, -.25], [-2.9, 0, .25], at='hit', dur=5, fade=.12)]), 'kid1': A('surprised', at=[-2.3, 0, 2.6], face=165, scale=.72), 'kid2': A('shock', at=[2.3, 0, 2.6], face=-165, scale=.72)},
     RAW([.6, 3.0, 9.4], [0, 3.7, -2.4], [.3, 2.8, 9.0], [0, 4.3, -2.4], f=66, S=10), [SF('stretch', .1, .5), SF('wood_break', 'hit', 1.2), {'shake': .12, 'at': 'hit', 'sfx': False}],
     props=[PR('rubble', [0, 6.9, -2.4], r=1.15, at0='hit', colors=CEIL, n=34, size=.7, v=.5, down=True, floor=-6.8, dust='#ffffff')], exposure=.62)
shot(10, 12, 'suburb', {'neighbor': A('proud', at=[0, .3, 4.2], househat=True, do=[D('walk', 0, .5, to=[0, .3, 5.2]), D('handsonhips', .8, 3), {'eyes': 'up', 'at': 'hat'}])},
     RAW([1.4, 2.4, 22], [0, 4.9, 5], [.8, 2.4, 20], f=52, S=13), [SF('door_creak', .2, .7), SF('boing', 'hat', .35), ST('house', 'house', [.83, .12], .15, sfx='pop_small')])
shot(13, 16, 'suburb', {'dad': A('surprised', at=[0, -6.5, -11], scale=3.0, do=[D('fly', 'head-0.05', .55, to=[0, .6, -11], face='front'), X('terrified', 'roof'), POSE([-.3, 0, -2.4], [-.3, 0, 2.4], at='through', dur=6)]), 'sam': A('shock', at=[-2.8, .3, 4.6], face=168), 'mom': A('shock', at=[2.6, .3, 4.4], face=-165, do=[D('armsup', 'through', 5)])},
     RAW([1.6, 2.6, 21], [0, 7.6, -8], [.8, 2.6, 19.5], [0, 10.5, -8], f=62, S=18), [SF('roof_break', 'head+0.1', .7), {'shake': .15, 'at': 'head+0.12', 'dur': .5, 'sfx': False}, SF('rubble_fall', 'roof', .5)],
     props=[PR('rubble', [0, 8.6, -11], r=3.0, at0='head+0.12', colors=TILES, n=80, size=1.1, floor=-8.4)])
shot(17, 19, 'suburb', {'dad': A('terrified', at=[0, .6, -11], scale=3.0, talk=['i', 'he'], do=[D('headshake', 'no', .9), POSE([-.3, 0, -2.4], [-.3, 0, 2.4])])},
     RAW([1.5, 14.2, 7.5], [0, 14.4, -11], [.8, 14.2, 5.5], f=48, S=14), [], props=[PR('rubble', [0, 8.6, -11], r=3.0, at0=-9, colors=TILES, n=1, size=1.1)])
shot(20, 21, 'suburb', None, RAW([.6, 4.6, 19], [0, 4.0, 5], [.3, 4.5, 17], f=48, S=12), [SF('murmur', 0, .7)], extras={'walkers': 0, 'crowd': {'n': 9, 'rows': 2, 'center': [0, .3, 5.5], 'yaw': 0, 'spacing': 2.7, 'expr': 'sus', 'do': [{'do': 'armscross', 'at': 0, 'dur': 5}]}})
shot(22, 22, 'suburb', {'sam': A('sus', at=[0, .3, 4.4], bird=BIRD(), do=[D('headshake', 0, .8)])}, C('sam', 'medium', look=[.45, .3, 0]))
shot(23, 24, 'suburb', {'dad': A('cry', at=[0, 6, -6], scale=2.6, do=[D('fly', 0, 1.9, to=[2, 17, -12], face='front'), D('dangle', 0, 9)]), 'sam': A('sad', at=[-1.6, .3, 7], face=170, do=[D('reach', .2, 3)])},
     RAW([-2, 2.6, 25], [0, 14, -7], [-1.6, 2.4, 25.5], [1.2, 21, -10], f=70, S=22), [SF('helicopter', 0, .75)],
     props=[PR('helis', [0, 6, -6], R=7.5, h=22, y0=13.2, dy=3.2, hs=.95, move={'to': [2, 17, -12], 'at': 0, 'dur': 1.9})])
# ---------------------------------------------------------------- Sam and Kevin
shot(25, 25, 'suburb', {'sam': A('smile', at=[0, .3, 4], bird=BIRD(), do=[D('wave', 0, .8)])}, C('sam', 'medium', look=[.45, .3, 0]))
shot(26, 27, 'school', {'sam': A('embarrassed', at=[0, 0, 6], scale=.66, bird=BIRD(), do=[{'eyes': 'up', 'at': .4}, D('shrug', .9, .8)]), 'bully': A('smirk', at=[-3.0, 0, 5.0], face=24, do=[D('point', .1, 2, dir='side')]), 'girl': A('grin', at=[3.2, 0, 5.0], face=-24, do=[D('armscross', 0, 3)])}, RAW([.4, 3.6, 21], [0, 3.3, 6], [.2, 3.4, 19.4], f=48, S=11), [SF('boop', 'shortest', .5)])
shot(28, 31, 'suburb', {'sam': A('embarrassed', at=[-.5, .3, 4], bird=BIRD(talk=['repeats', 'end'], look=['repeats', -35]), do=[{'eyes': 'left', 'at': 'repeats'}, D('facepalm', 'everything', 1)])}, RAW([1.2, 5.3, 12.6], [.35, 5.0, 4], [1.0, 5.3, 11.4], f=46, S=6), [SF('parrot1', 'repeats-0.05', .85), SF('parrot2', 'everything', .8), POP('KEVIN', 'kevin', '#7dff6a', (.5, .08), .13, gain=.4)])
# ---------------------------------------------------------------- bigger than the school
shot(32, 36, 'school', {'sam': A('sleepy', at=[0, -32, -31], scale=8, do=[D('yawn', 0, 1.0), D('fly', .1, 1.2, to=[0, -4, -31], face='front'), X('surprised', 'bigger'), X('shock', 'school'), D('look', 'school', 2, down=.45)])},
     RAW([4, 2.4, 32], [0, 14, -22], [2, 2.2, 31], [0, 25, -26], f=70, S=38), [SF('stretch', .3, .6), SF('thud', 1.0, .8), SF('impact', 'school', .4), {'shake': .08, 'at': 1.1, 'sfx': False}],
     extras={'walkers': 0, 'crowd': {'n': 8, 'rows': 1, 'center': [0, 0, 8], 'yaw': 180, 'spacing': 3.0, 'expr': 'shock', 'do': [{'do': 'armsup', 'at': 1.1, 'dur': 5}]}})
shot(37, 39, 'kitchen', {'mom': A('shock', at=[3.9, 0, 1.6], face=-35, do=[D('armsup', .1, 4)])}, RAW([1.2, 3.0, 15.0], [.4, 1.6, 0], [.9, 2.8, 14.4], f=60, S=10), [SF('thud', .1, 1), SF('glass_break', .15, .5), SF('thud', 'kitchen', .8), {'shake': .1, 'at': .1, 'sfx': False}], props=[PR('giantlegs', [-1.5, 0, -.4], scale=.72)])
shot(40, 42, 'opensky', {'sam': A('surprised', at=[0, -1.5, 0], do=[{'eyes': 'left', 'at': .4}, {'eyes': 'right', 'at': .9}, D('look', .3, 1.2, yaw=.4)])}, RAW([1, 4.6, 14], [0, 3.6, 0], [.5, 4.4, 12.6], f=48, S=8), [SF('wind', 0, .8), SF('wing_flap', .2, .5)], setOpts={'birds': True, 'v': 0}, props=[PR('cloudring', [0, .7, 0], R=3.0, s=1.2, n=28), PR('heli', [-7, 6.2, -5], scale=.22, move={'to': [7, 6.6, -4], 'at': 0, 'dur': 1.9})])
shot(43, 44, 'opensky', {'sam': A('worried', at=[0, -1.5, 0], do=[D('shrug', 'have', 1.0), {'eyes': 'camera', 'at': 0}])}, RAW([-.8, 3.6, 12], [0, 3.35, 0], [-.4, 3.6, 10.8], f=46, S=7), [], setOpts={'birds': False, 'v': 0}, props=[PR('cloudring', [0, .3, 0], R=3.2, s=1.1, n=26, seed=9)])
shot(45, 47, 'mountain', {'sam': A('surprised', at=[-20, 46, 14], scale=8, face=158)}, RAW([3, 92, 66], [0, 56, -70], [8, 118, 30], [0, 34, -140], f=56, S=70), [SF('wind', 0, .8), SF('riser', .6, .4)], setOpts={'low': True}, props=[PR('giantcrowd', [0, 0, -178], n=300, k=5.4, w=210, d=170)])
shot(48, 49, 'mountain', None, RAW([-22, 50, -160], [-6, 14, -238], [18, 44, -166], [6, 14, -243], f=56, S=60), [SF('impact', .05, .5), SF('sob', .1, .45), POP('HUNDREDS', 'hundreds', '#ffd21f', (.5, .08), .12, gain=.5)], setOpts={'low': True}, props=[PR('giantcrowd', [0, 0, -206], n=300, k=5.4, w=210, d=170)])
shot(50, 51, 'mountain', {'dad': A('cry', at=[0, 0, -206], scale=6, do=[X('sob', 'crying')])}, RAW([6, 27, -168], [0, 23, -206], [3, 27, -172], f=46, S=36), [SF('sob', 'crying+0.3', .75)], setOpts={'low': True}, props=[PR('giantcrowd', [0, 0, -228], n=200, k=5.4, w=200, d=150, seed=5)])
# ---------------------------------------------------------------- the mayor
NOSE = lambda **k: {'on': 'nose', 'scale': .25, 'yaw': 24, **k}
CR2 = lambda s=9: PR('cloudring', [0, .5, 0], R=3.2, s=1.1, n=26, seed=s)
shot(52, 54, 'opensky', {'sam': A('surprised', at=[0, -1.5, 0], face=-20, bird=NOSE(land='landed'), do=[X('crossed', 'landed')])}, RAW([.7, 3.7, 10.4], [0, 3.55, 0], [.4, 3.7, 8.6], f=44, S=5), [SF('wing_flap', .25, .9), SF('boop', 'landed', .6)], setOpts={'birds': False, 'v': 0}, props=[CR2()])
shot(55, 57, 'opensky', {'sam': A('crossed', at=[0, -1.5, 0], face=-20, bird=NOSE(talk=[0, 'end'], scale=.27))}, RAW([.5, 3.75, 7.6], [0, 3.55, 0], [.3, 3.75, 6.6], f=44, S=4), [SF('parrot3', 'tell+0.25', .8), SF('parrot1', 'he-0.1', 1.0), {'punch': .06, 'at': 'he'}], setOpts={'birds': False, 'v': 0}, props=[CR2()])
shot(58, 59, 'opensky', {'sam': A('shock', at=[0, -1.5, 0], face=-20, bird=NOSE())}, RAW([-.4, 3.8, 9], [0, 3.6, 0], [-.2, 3.8, 7.4], f=44, S=5), [SF('gasp_hit', 'mayor', .5), {'punch': .12, 'at': 'mayor'}], setOpts={'birds': False, 'v': 0}, props=[CR2()])
shot(60, 62, 'plaza', {'mayor': A('smirk', at=[0, 0, 9], scale=.34, do=[D('handsonhips', 0, 9), X('angry', 'tiniest')]), 'guardL': A('blank', at=[-1.9, 0, 8.4], face=20), 'guardR': A('blank', at=[1.9, 0, 8.4], face=-20)},
     RAW([.6, 4.9, 20], [0, 4.6, 8.5], [.3, 1.5, 13.4], [0, 1.2, 9], f=46, S=8, ease='inout'), [SF('squeak', 'tiniest', .6)])
shot(63, 66, 'bedroom', {'sam': A('asleep', spot='bed'), 'mayor': A('evil', at=[-4.0, 1.9, -5.0], face=80, scale=.3, do=[D('talk', 0, 9)])}, RAW([-.6, 6.3, -1.4], [-2.9, 2.2, -5.0], [-.9, 5.8, -2.0], f=46, S=5), [SF('whisper', 'whispers-0.1', 1.3)], mood='night', exposure=1.6,
     props=[PR('secrets', [0, 0, 0], src=[-3.7, 3.2, -4.8], to=[-2.9, 2.6, -5.0], at0='whispers', n=9, gap=.2, dur=.8, size=.42, arc=.75, wob=.15)])
shot(67, 67, 'suburb', {'mom2': A('surprised', at=[-1.9, .3, 2], face=10, grow=[[.1, 1.75, .5, 'back']]), 'boy': A('shock', at=[1.7, .3, 2], face=-10, scale=.8, grow=[[.22, 2.3, .5, 'back']])}, RAW([.5, 1.8, 19], [0, 4.6, 2], [.3, 1.8, 18], f=54, S=14), [SF('stretch', .05, .8), SF('boing', .2, .4)])
shot(68, 68, 'plaza', {'mayor': A('angry', at=[-.35, 0, 9], scale=.34, do=[D('jump', .1, .4), D('jump', .55, .4)])}, RAW([.5, 1.6, 14.6], [.1, 1.25, 9], [.4, 1.6, 14.0], f=42, S=4), [SF('squeak', .1, .4), SF('squeak', .6, .5)], props=[PR('heightchart', [.75, 0, 8.4], h=5, mark=1.95, at0=99, t0='ME', scale=.62)])
# ---------------------------------------------------------------- telling
shot(69, 71, 'opensky', {'sam': A('determined', at=[0, -1.5, 0], talk=True, face=-20, bird=NOSE(scale=.26, look=[0, -60]))}, RAW([.6, 3.7, 9.4], [0, 3.5, 0], [.4, 3.7, 8.4], f=44, S=5), [], setOpts={'birds': False, 'v': 0}, props=[CR2()])
shot(72, 74, 'opensky', {'sam': A('strain', at=[0, -1.5, 0], do=[X('surprised', 0), D('stretch', 0, 2), D('look', 0, 3, yaw=0, down=-.2)], grow=[[0, 1.14, 2.2]])}, RAW([.9, 3.6, 13], [0, 3.6, 0], [.4, 3.7, 10.5], f=48, S=7), [SF('inhale', .0, 1.4), SF('wind', .2, .8)], setOpts={'birds': False, 'v': 0}, props=[PR('inhale', [0, 2.9, .8], at0=.1, s=.8), PR('cloudring', [0, .2, 0], R=3.4, s=1.1, n=22, seed=9)])
SHOUT = lambda **k: PR('shout', [0, 2.75, .9], **k)
shot(75, 75, 'opensky', {'sam': A('angry', at=[0, -1.5, 0], talk=True, do=[POSE([-2.2, 0, -.55], [-2.2, 0, .55])])}, RAW([.6, 3.3, 11], [0, 3.3, 0], [.3, 3.3, 9.6], f=46, S=6), [{'shake': .08, 'at': 0, 'dur': 1, 'sfx': False}], setOpts={'birds': False, 'v': 0}, props=[SHOUT(), CR2()])
shot(76, 76, 'park', {'mayor': A('happy', at=[17, 3.2, -7.9], scale=.5, do=[D('armsup', 0, 9), D('slide', .15, .7, to=[17, .35, -2.8]), X('shock', .85)])}, RAW([20.5, 3.4, 8.5], [16.6, 2.4, -5], [19.5, 3.0, 6.5], [16.8, 1.8, -4], f=50, S=9), [SF('slidewhistle', .1, .5), SF('boing', .85, .3)], props=[PR('sign', [13.2, 0, -1.2], text="MAYOR\nONLY", scale=.9, yaw=14)])
shot(77, 79, 'school', {'teacher': A('shock', at=[0, 0, -4], scale=5.2, grow=[['pop', .1923, .32]], do=[X('happy', 'teacher'), D('cheer', 'teacher', 2)])}, RAW([2, 3.0, 24], [0, 11, -4], [1, 3.4, 8], [0, 3.4, -4], f=60, S=16, ease='expoIn' if False else 'inout'), [SF('balloon_pop', 'pop+0.06', .85), SF('balloon_deflate', 'pop+0.05', .7), {'burst': [0, 8, -3], 'at': 'pop'} if False else SF('ding', 'shrank', .4)],
     props=[PR('secrets', [0, 0, 0], src=[0, 14, -3], to=[16, 30, -20], at0='pop', n=8, gap=.04, dur=.8, size=2.4, arc=2, ease='out')])
shot(80, 80, 'opensky', {'sam': A('angry', at=[0, -1.5, 0], talk=True, do=[POSE([-2.2, 0, -.55], [-2.2, 0, .55])])}, RAW([-.6, 3.3, 9], [0, 3.35, 0], [-.4, 3.3, 8.4], f=46, S=5), [{'shake': .08, 'at': 0, 'dur': 1, 'sfx': False}], setOpts={'birds': False, 'v': 0}, props=[SHOUT(), CR2()])
shot(81, 82, 'kitchen', {'mayor': A('happy', at=[0, 0, 5.2], scale=.6, do=[D('eat', 0, 1.0), X('shock', 'cakes+0.15')])}, RAW([.5, 3.4, 13.4], [0, 2.3, 5], [.3, 3.0, 12.2], f=46, S=7), [SF('munch', 0, .8), SF('gasp_m', 'cakes+0.1', .6)], props=[PR('cake', [x, y, z], scale=s) for x, y, z, s in [(-2.3, 0, 5.2, 1), (-2.3, 1.0, 5.2, .85), (-2.3, 1.85, 5.2, .7), (2.3, 0, 5.2, 1), (2.3, 1.0, 5.2, .85), (2.3, 1.85, 5.2, .7), (-1.1, 0, 3, 1.1), (1.2, 0, 3, 1.1), (-1.1, 1.1, 3, 1), (1.2, 1.1, 3, 1), (0, 2.2, 3, 1), (0, 0, 6.6, .55)]])
shot(83, 84, 'suburb', {'neighbor': A('shock', at=[0, .3, 4], scale=2.0, househat={'off': 'pop'}, grow=[['pop', .5, .3]], do=[X('happy', 'neighbor'), D('cheer', 'neighbor', 2)])}, RAW([1.2, 2.6, 20], [0, 6.4, 4], [.6, 3.0, 14], [0, 3.8, 4], f=54, S=14, ease='inout'), [SF('balloon_pop', 'pop+0.06', .85), SF('roof_break', 'pop+0.65', .5)])
shot(85, 86, 'plaza', {'mayorw': A('smirk', at=[0, 0, 8], hatoff='wig', do=[D('handsonhips', 0, .45), X('shock', 'wig+0.12'), POSE([-2.7, 0, -.4], [-2.7, 0, .4], at='wig+0.15', dur=5, fade=.1)])}, C('mayorw', 'medium', look=[0, .5, 0]), [SF('swish', 'wig', .9), SF('gasp_m', 'wig+0.1', .7)])
shot(87, 89, 'mountain', {'dad': A('shock', at=[0, 0, -206], scale=6, grow=[['c89', .2, .3]])}, RAW([-6, 32, -156], [0, 16, -220], [4, 28, -164], [0, 13, -225], f=58, S=50), [SF('balloon_pop', 'c87+0.06', .85), SF('balloon_pop', 'c88+0.06', .85), SF('balloon_pop', 'c89+0.06', .95), SF('cheer', 'c89', .5)], setOpts={'low': True}, props=[PR('giantcrowd', [0, 0, -222], n=240, k=5.4, w=200, d=150, seed=5, pop=['c87', 'c88', 'c89'])])
# ---------------------------------------------------------------- the mayor grows
shot(90, 92, 'plaza', {'mayor': A('terrified', at=[0, 0, 8], scale=.34, grow=[['flew', 1.5, 1.2]], do=[D('panic', 0, 9)])}, RAW([1.4, 3.4, 20], [0, 4.2, 7], [.8, 2.6, 17.5], [0, 2.6, 8], f=54, S=12), [SF('whoosh_long', 0, .9), SF('sparkle', 'flew', .6), SF('whoosh', 'back', .6)],
     props=[PR('secrets', [0, 0, 0], src=[[-14, 13, -6], [13, 15, -8], [-9, 18, -12], [16, 9, 0], [0, 20, -14], [-15, 7, 2]], to=[0, 1.6, 8.1], at0=-.5, n=40, gap=.06, dur=.95, size=1.5, arc=1.5)])
shot(93, 94, 'plaza', {'mayor': A('shock', at=[0, 0, 0], grow=[[0, 2.6, .5, 'back'], ['and', 6.5, .75, 'back']], do=[POSE([-.3, 0, -1.7], [-.3, 0, 1.7]), X('terrified', 'and')])}, RAW([2, 2.6, 24], [0, 5, 0], [1, 1.6, 27], [0, 22, 0], f=68, S=26), [SF('stretch', 0, .55), SF('impact', .4, .45), SF('stretch', 'and', .6), SF('impact', 'and+0.5', .8), {'shake': .12, 'at': .4, 'sfx': False}, {'shake': .16, 'at': 'and+0.5', 'sfx': False}], extras=CR(8, 9, spacing=3.4, aisle=True, yaw=180, expr='shock', do=[{'do': 'armsup', 'at': 0, 'dur': 5}]))
MOONSKY = dict(mood='golden', exposure=.95, setOpts={'birds': False, 'v': 0})
shot(95, 97, 'opensky', {'mayor': A('strain', at=[0, -7.5, 0], hatoff='bonk', do=[D('fly', -.35, .42, to=[0, -2.2, 0], face='front'), D('fly', .1, .5, to=[0, -3.2, 0], face='front'), X('dizzy', 'bonk+0.1')])}, RAW([1.2, 3.0, 21], [0, 2.7, 0], [.6, 3.0, 18.5], f=54, S=13), [SF('bonk', 0.02, 1.5), {'shake': .16, 'at': .04, 'sfx': False}, ST('star', 'he', [.2, .3], .12, sfx=False), ST('star', 'hit', [.8, .36], .12, sfx=False)], props=[PR('moon', [0, 6.75, 0], r=3.5, bonk=.04), PR('cloudring', [0, -2.4, 0], R=3.6, s=1.2, n=24, seed=9)], **MOONSKY)
# ---------------------------------------------------------------- home
shot(98, 100, 'suburb', {'dad': A('cry', at=[-1.0, .3, 4], face=72, do=[D('hug', 0, 4), X('touched', 'believe')]), 'sam': A('touched', at=[.95, .3, 4], face=-75, scale=.8, talk=['i', 'end'], do=[D('hug', 0, 4)])}, C([0, 4.0, 4], 'full', fov=40), [ST('heart', 'believe', [.8, .13], .17, sfx='pop_small')], mood='golden')
shot(101, 103, 'plaza', {'teacher': A('happy', at=[-3.0, 0, 8]), 'neighbor': A('grin', at=[0, 0, 7.2], househat=False, do=[D('cheer', 0, 3)]), 'dad': A('happy', at=[3.0, 0, 8])}, RAW([-.8, 5.0, 24.5], [0, 3.8, 6], [.5, 4.8, 22.5], f=52, S=13), [SF('cheer', .35, .25)], extras=CR(14, 2, expr='happy', do=[{'do': 'cheer', 'at': 0, 'dur': 5}]))
shot(104, 107, 'bedroom', {'sam': A('sleepy', at=[2.3, 0, 1.0], scale=.9, grow=[['two', 1.09, .35, 'back']], do=[D('yawn', 0, .9), X('surprised', 'two'), {'eyes': 'up', 'at': 'two'}])}, RAW([2.0, 4.2, 12.4], [3.0, 3.9, 1], [2.4, 4.4, 11], [3.1, 4.1, 1], f=48, S=8), [SF('stretch', 'two', .5), SF('ding', 'inches', .6), POP('+2 INCHES', 'inches', '#ff5a4d', (.5, .08), .11, gain=.4)], props=[PR('heightchart', [2.4, 0, .1], h=6.6, mark=4.85, at0='two', up=.45)])
shot(108, 109, 'kitchen', {'mom': A('sus', at=[0, 0, 5], talk=['any', 'asked'], do=[D('handsonhips', 0, 4), D('look', .1, 2, yaw=0, down=.12)])}, C('mom', 'medium', look=[0, .3, 0]))
shot(110, 110, 'kitchen', {'sam': A('nervous', at=[0, 0, 5], talk=True, bird=BIRD(), do=[D('shrug', 0, .7), {'eyes': 'right', 'at': .3}])}, C('sam', 'medium', look=[.4, .3, 0]))
shot(111, 112, 'kitchen', {'sam': A('nervous', at=[-.5, 0, 5], bird=BIRD(look=['looked', -58]), do=[{'eyes': 'left', 'at': 'at'}])}, RAW([1.0, 5.0, 12.4], [.15, 4.7, 5], [.8, 5.0, 11.2], f=44, S=5), [SF('parrot2', 'kevin', .6), SF('squeak', 'looked', .4)])
shot(113, 113, 'kitchen', {'sam': A('terrified', at=[0, 0, 4], bird=BIRD(talk=[0, 9]), grow=[[.28, 1.33, .32]], do=[POSE([-2.9, 0, -.25], [-2.9, 0, .25], at=.5, dur=5, fade=.1)])}, RAW([.6, 3.0, 14.8], [0, 3.9, 4], [.3, 2.8, 13.4], [0, 4.6, 4], f=56, S=9), [SF('stretch', .2, .6), SF('wood_break', .58, 1.1), {'shake': .14, 'at': .58, 'sfx': False}], props=[PR('rubble', [0, 6.9, 4], r=1.2, at0=.56, colors=CEIL, n=34, size=.7, v=.5, down=True, floor=-6.8, dust='#ffffff')], exposure=.62)
MAY = {'preset': 'mayor', 'skin': '#e9b98f', 'hair': 'bald'}
story = {
  'title': 'In This Town, Secrets Make You Bigger', 'fps': 30, 'width': 720, 'height': 1280, 'tail': 1.2,
  'style': {'caption': {'preset': 'bold'}},
  'cast': {
    'sam': {'preset': 'hero'}, 'mom': {'preset': 'mom', 'skin': '#eab98e', 'extras': ['bigfreckles', 'lashes']}, 'dad': {'preset': 'dad', 'shirt': '#ff8a2a'},
    'teacher': {'top': 'sweater', 'shirt': '#e8457a', 'pants': '#33384a', 'hair': 'bun', 'hairColor': '#5a3a1e', 'skin': '#c58c5c', 'extras': ['glasses', 'lashes']},
    'neighbor': {'skin': '#8a5a36', 'top': 'plaid', 'shirt': '#2fae5a', 'pants': '#6b4a2b', 'hair': 'short', 'hairColor': '#1b120c', 'extras': ['stache']},
    'mom2': {'skin': '#a5714a', 'top': 'sweater', 'shirt': '#ff7a3a', 'pants': '#33384a', 'hair': 'curly', 'hairColor': '#2a1810', 'extras': ['lashes']},
    'boy': {'preset': 'boy', 'skin': '#c58c5c'}, 'bully': {'preset': 'bully'}, 'girl': {'preset': 'girl'},
    'g1': {'skin': '#f5cd30', 'top': 'hoodie', 'shirt': '#8e44d6', 'hair': 'messy', 'hairColor': '#3b2716'}, 'g2': {'skin': '#e9b98f', 'top': 'stripes', 'shirt': '#e8352e', 'hair': 'pony', 'hairColor': '#b8412a', 'extras': ['lashes']},
    'guardL': {'preset': 'guard'}, 'guardR': {'preset': 'guard', 'skin': '#c58c5c'},
    'mayor': MAY, 'mayorw': {**MAY, 'hat': 'wig', 'hatColor': '#f2c230'}},
  'music': [{'at': 'c0', 'mood': 'tension'}, {'at': 'c10', 'mood': 'funny'}, {'at': 'c13', 'mood': 'tension'}, {'at': 'c20', 'mood': 'sad'}, {'at': 'c25', 'mood': 'funny'}, {'at': 'c32', 'mood': 'mystery'}, {'at': 'c40', 'mood': 'wonder'}, {'at': 'c48', 'mood': 'sad'}, {'at': 'c55', 'mood': 'mystery'}, {'at': 'c60', 'mood': 'spooky'}, {'at': 'c69', 'mood': 'tension'}, {'at': 'c75', 'mood': 'epic'}, {'at': 'c90', 'mood': 'chase'}, {'at': 'c98', 'mood': 'wonder'}, {'at': 'c101', 'mood': 'happy'}, {'at': 'c108', 'mood': 'funny'}],
  'shots': shots}
json.dump(story, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'story.json'), 'w'), indent=1)
print(len(shots), 'shots'); n = [i for s in shots for i in range(s['c'][0], s['c'][1] + 1)]; assert n == list(range(114)), [a for a, b in zip(n, range(114)) if a != b][:3]
