"""Writes story.json for "Everyone Has The Same Face"."""
import json, os
shots = []
def shot(a, b, set_, cast=None, cam=None, fx=None, **k):
    s = {'c': [a, b], 'set': set_}
    if set_ == 'plaza': s['setOpts'] = {'open': True}
    if set_ in ('suburb', 'school', 'plaza', 'park'): s['extras'] = {'walkers': 0}
    if set_ in ('kitchen', 'bedroom'): s['exposure'] = .78
    if set_ == 'cafeteria': s['exposure'] = .85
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


OFF = {'facemask': False}
CR = lambda n=21, z=0, **k: {'crowd': {'n': n, 'rows': max(1, n // 7), 'center': [0, 0, z], 'yaw': 0, 'spacing': 2.8, **k}}
def ppl(names, z=5, gap=2.9, expr='smile', y=0, dz=.8, **k): return {n: A(expr, at=[(i - (len(names) - 1) / 2) * gap, y, z + (i % 2) * dz], **k) for i, n in enumerate(names)}
GRAB = lambda n=0: D('pose', 0, 9, fade=.01, pose={'aR': [-1.35, .25, 0], 'aL': [-.3, 0, .1]})
TAP = lambda at, dur=1.0, times=2: D('nosetap', at, dur, times=times)
# ---------------------------------------------------------------- the rule
shot(0, 1, 'plaza', {**ppl(['chef', 'mom2', 'cop', 'girl'], 6, 2.9), 'grandma': A('smile', at=[-1.5, 0, 9.3], do=[D('wave', 0, 2)]), 'worker': A('smile', at=[1.5, 0, 9.3])}, RAW([1.8, 4.6, 24], [0, 4.3, 6], [.8, 4.4, 20.5], f=52, S=12), [], extras={'walkers': 4})
shot(2, 2, 'plaza', {'grandma': A('smile', at=[-1.9, 0, 8]), 'girl': A('smile', at=[0, 0, 8.6]), 'worker': A('smile', at=[1.9, 0, 8])}, RAW([0, 4.7, 17.2], [0, 4.5, 8], [0, 4.7, 14.6], f=42, S=6), [{'punch': .08, 'at': 'same'}, SF('boop', 'same', .7)])
shot(3, 4, 'plaza', {'odd': A('scared', at=[0, 0, 8.2], do=[D('tremble', .3, 2)], **OFF), 'chef': A('smile', at=[-2.9, 0, 6.6], face=60), 'mom2': A('smile', at=[2.9, 0, 6.6], face=-60), 'worker': A('smile', at=[-1.6, 0, 4.4], face=20), 'grandma': A('smile', at=[1.6, 0, 4.4], face=-20)}, RAW([.8, 4.6, 20.5], [0, 4.4, 7], [.4, 4.6, 17.5], f=48, S=10), [ST('exclaim', 'different', [.82, .14], .2)])
shot(5, 7, 'plaza', {'odd': A('terrified', at=[1.5, 0, 8.4], do=[D('slide', 'take', 1.4, to=[-2.8, 0, 8.4]), D('panic', 'take', 2)], **OFF), 'cop': A('smile', at=[-.6, 0, 8.6], face=90, do=[D('walk', 'take', 1.4, to=[-4.6, 0, 8.6], face=90), GRAB()]), 'cop2': A('smile', at=[3.6, 0, 8.2], face=-90, do=[D('walk', 'take', 1.4, to=[-.7, 0, 8.2], face=-90), GRAB()])}, RAW([.2, 4.4, 27], [-.6, 4.1, 7], [-1.6, 4.4, 26], [-2.0, 4.1, 7], f=56, S=14), [SF('siren', 0, .5)], props=[PR('van', [-6.6, 0, 4.6], yaw=0, face=True, color='#f2f5fb', drive=0)])
# ---------------------------------------------------------------- nobody knows who's who
shot(8, 9, 'suburb', {'neighbor': A('smile', at=[-1.7, .3, 3.6], face=60, do=[D('point', 0, 1), D('shrug', .9, .9)]), 'mom2': A('smile', at=[1.7, .3, 3.6], face=-60, do=[D('shrug', .3, .9)])}, RAW([.4, 4.4, 16.5], [0, 4.4, 3.6], [.2, 4.3, 15], f=48, S=10), [ST('question', 'nobody', [.24, .13], .2), ST('question', "who's", [.76, .13], .2)])
shot(10, 12, 'school', {'teacher': A('smile', at=[-1.8, 0, 8], face=70, hold={'type': 'paper', 'text': 'HOMEWORK'}, do=[D('pose', 'homework', 3, pose={'aR': [-1.35, .1, 0]})]), 'mailman': A('smile', at=[1.8, 0, 8], face=-50, do=[D('shrug', 'mailman', 1)])}, RAW([.4, 4.3, 21.5], [0, 4.3, 8], [.2, 4.3, 20], f=48, S=10), [SF('swish_soft', 'homework', .8)])
shot(13, 15, 'suburb', {'dad': A('smile', at=[0, .3, 5.6], face=0, do=[D('wave', 'home', 1.2)]), 'mom2': A('smile', at=[-1.9, .3, 3.4]), 'boy': A('smile', at=[-3.0, .3, 6.2], scale=.72), 'girl': A('smile', at=[2.6, .3, 6.2], scale=.72), 'grandma': A('smile', at=[2.0, .3, 3.4])}, RAW([1.0, 4.4, 21], [.4, 4.2, 4], [.6, 4.4, 19.5], f=52, S=12), [POP('WRONG FAMILY', 'wrong', '#ff4d4d', (.5, .1), .1, gain=.6), SF('buzzer', 'wrong', .4)])
shot(16, 19, 'kitchen', {'mom': A('smile', at=[0, 0, 5], face=-14, do=[TAP('taps', 1.5)])}, C('mom', 'medium', look=[0, .7, 0]), [SF('boop', 'nose-0.25', .9), SF('boop', 'twice', .9)])
shot(20, 21, 'kitchen', {'mom': A('smile', at=[-1.2, 0, 5], face=70, do=[D('hug', "me", 2)]), 'sam': A('smile', at=[1.2, 0, 5], face=-75, scale=.86, do=[TAP(0, .9), D('hug', "me+0.1", 2)])}, RAW([.4, 4.3, 15], [0, 4.2, 5], [.2, 4.2, 14], f=48, S=9), [ST('heart', 'me', [.78, .13], .18, sfx='pop_small')])
shot(22, 22, 'suburb', {'sam': A('smile', at=[0, .3, 3.6], do=[D('wave', 0, .9)])}, C('sam', 'medium', look=[0, .5, 0]))
shot(23, 24, 'bedroom', {'sam': A('sleepy', spot='bed', do=[X('surprised', 'woke')], **OFF)}, C('sam', 'full', angle='top'), [SF('day_chime', 0, .4)])
MIR = lambda: PR('mirror', [0, 0, 2.2], y=4.0, w=4.0, h=4.6)
shot(25, 26, 'bedroom', {'sam': A('surprised', at=[-2.0, 0, 6.2], face=165, scale=.86, **OFF), 'samm': A('surprised', at=[.2, 0, .6], face=-8, do=[X('terrified', 'face'), D('gasp', 'face', .8)], **OFF)}, RAW([-.9, 4.5, 12.0], [.1, 4.1, 1], [-.6, 4.4, 10.8], f=44, S=8), [SF('gasp_hit', 'face', .5), ST('exclaim', 'face', [.8, .12], .18)], props=[MIR()])
shot(27, 27, 'bedroom', {'mom': A('smile', at=[0, 0, 5], do=[D('panic', .1, 1.4), D('shake', .1, 1.4)])}, C('mom', 'medium', look=[0, .5, 0], move='zoom-in'), [{'shake': .08, 'at': .1, 'sfx': False}, SF('gasp_hit', .1, .6), ST('exclaim', .1, [.18, .14], .2)])
shot(28, 31, 'kitchen', {'mom': A('smile', at=[0, 0, 5], hold={'type': 'plateface', 'drawn': 'paper', 'x': .95, 'r': .85, 'rx': 1.05}, do=[D('pose', 0, 9, fade=.01, pose={'aR': [-1.05, .3, 0], 'aL': [-1.05, -.45, 0]})])}, C('mom', 'medium', look=[0, .1, 0]), [SF('marker', 0, .9), SF('sparkle', 'plate', .5)])
shot(32, 33, 'kitchen', {'sam': A('smile', at=[0, 0, 5], facemask='plate', scale=.86, do=[D('nod', .5, .6)])}, C('sam', 'medium', look=[0, .4, 0]), [SF('boop', 0, .7)])
shot(33, 34, 'kitchen', {'mom': A('smile', at=[-1.4, 0, 5], face=50, do=[D('point', 0, 2)]), 'sam': A('smile', at=[1.6, 0, 5], face=-40, facemask='plate', scale=.8, do=[D('salute', 'laugh', 1)])}, RAW([.3, 4.3, 15], [0, 4.2, 5], [.2, 4.2, 14], f=48, S=9), [ST('no', 'laugh', [.5, .12], .18)])
shots[-2]['c'] = [32, 32]
# ---------------------------------------------------------------- school
shot(35, 36, 'cafeteria', {'boy': A('smile', at=[-2.6, 0, 4.6], face=20), 'sam': A('smile', at=[0, 0, 5.4], facemask='plate', scale=.92, hold={'type': 'pizza'}), 'girl': A('smile', at=[2.6, 0, 4.6], face=-20)}, RAW([1.0, 4.6, 17], [0, 4.2, 4], [.5, 4.4, 15.2], f=52, S=11), [], extras=CR(14, -2))
shot(37, 38, 'cafeteria', {'sam': A('shock', at=[0, 0, 5.4], facemask={'plateoff': 'sneezed+0.1'}, do=[D('sneeze', 0, 1.4), X('terrified', 'sneezed+0.35')])}, C('sam', 'medium', look=[0, .5, 0], move='zoom-in'), [SF('sneeze', 'sneezed', 1.2), {'shake': .1, 'at': 'sneezed+0.1', 'sfx': False}], extras=CR(14, -4))
shot(39, 40, 'cafeteria', {'boy': A('smile', at=[-3.4, 0, 3], face=60), 'girl': A('smile', at=[3.4, 0, 3], face=-60)}, RAW([0, 4.2, 17], [-1.5, 4.8, 3], [0, 4.4, 16], [1.5, 5.4, 3], f=54, S=12), [SF('whoosh_long', 0, .8)], props=[PR('plateface', [-4.2, 4.0, 7], whirl=True, r=1.15, move={'to': [4.4, 6.4, 5], 'at': 0, 'dur': 1.25})], extras=CR(14, -3))
shot(41, 42, 'cafeteria', {'sam': A('terrified', at=[0, 0, 9.6], face=180, scale=.86, **OFF)}, RAW([.9, 6.6, 18.2], [0, 3.8, 0], [.6, 6.0, 16.6], f=62, S=18), [SF('whoosh', 'heads', .7), SF('gasp_hit', 'turned', .7), {'punch': .1, 'at': 'turned'}], extras=CR(42, -8, rows=6, yaw=180, turn=['heads', 0], spacing=2.6))
shot(43, 43, 'school', None, RAW([1.5, 3.6, 24], [-.6, 4.6, 6], [.6, 3.6, 23], f=56, S=15), [SF('siren', 0, 1), {'shake': .03, 'at': 0, 'sfx': False}], props=[PR('van', [-13, 0, 10], face=True, color='#f2f5fb', move={'to': [.6, 0, 10], 'at': 0, 'dur': .75})])
shot(44, 44, 'suburb', {'sam': A('terrified', at=[2.4, 0, 8], scale=.86, do=[D('run', 0, 1.0, to=[-3.2, 0, 11])], **OFF), 'cop': A('smile', at=[6.4, 0, 6.4], do=[D('run', 0, 1.0, to=[1.8, 0, 8.4])]), 'cop2': A('smile', at=[8.4, 0, 7.6], do=[D('run', 0, 1.0, to=[3.8, 0, 9.6])])}, RAW([1.2, 4.0, 24], [.8, 3.8, 8], [-.6, 4.0, 23.5], [-.4, 3.8, 9], f=54, S=13), [SF('siren', 0, .5)])
# ---------------------------------------------------------------- the factory
shot(45, 46, 'maskfactory', {'sam': A('scared', at=[0, 0, 12.5], face=180, scale=.86, do=[D('sneak', 0, 1.2, to=[0, 0, 9.6], face=180)], **OFF)}, RAW([1.2, 4.4, 17], [0, 5.2, -4], [.6, 5.0, 16.6], [0, 5.8, -8], f=66, S=18), [SF('boom_low', 0, .3)])
shot(47, 48, 'maskfactory', None, RAW([-7.4, 7.0, -2.4], [-6.6, 6.9, -12], [5.4, 7.0, -2.8], [6.0, 6.9, -12], f=56, S=9), [SF('riser', 0, .5), SF('sparkle', 'face', .4)])
shot(49, 49, 'maskfactory', {'sam': A('shock', at=[0, 0, 4], hold={'type': 'facemask', 'x': .95, 'y': -.2}, do=[D('pose', 0, 9, fade=.01, pose={'aR': [-.98, .3, 0], 'aL': [-.98, -.4, 0]})], **OFF)}, C('sam', 'medium', look=[0, .1, 0]), [POP('MASKS', 'masks', '#ffd21f', (.5, .09), .15, gain=.7), SF('ding', 'masks', .4)])
shot(50, 51, 'plaza', {'worker': A('embarrassed', at=[-1.7, 0, 8], face=15, facemask={'lift': [.25, .45]}, do=[D('pose', .1, 3, pose={'aR': [-2.6, .3, 0]})]), 'grandma': A('laugh', at=[1.7, 0, 8], face=-15, facemask={'lift': [.65, .45]}, do=[D('pose', .5, 3, pose={'aR': [-2.6, .3, 0]})])}, RAW([.3, 5.0, 19.5], [0, 5.0, 8], [.1, 5.0, 18.4], f=48, S=10), [SF('pop', .3, .7), SF('pop', .7, .7)])
shot(52, 53, 'bedroom', {'sam': A('asleep', spot='bed', **OFF)}, RAW([5.4, 5.2, 8.6], [.6, 1.6, .5], [5.0, 4.8, 8.0], f=52, S=9), [SF('boing', 'fallen-0.1', .5), SF('clatter', 'off', .7), SF('snore', 0, .5)], props=[PR('facemask', [1.6, 0, 2.6], fall='just', y=3.0, dx=1.0, scale=1.25)], mood='night')
shot(54, 57, 'maskfactory', {'sam': A('surprised', at=[-1.6, 0, 9], face=15, scale=.86, do=[X('scared', 'voice'), {'eyes': 'left', 'at': .2}, D('turn', 'voice', .3, to=150)], **OFF), 'mayor': A('smirk', at=[2.8, 0, .4], face=-10, talk=['start', 'born'])}, RAW([.2, 4.4, 17], [.1, 4.7, 4], [.1, 4.3, 16.6], f=62, S=12), [SF('boom_low', 0, .3)])
shot(58, 59, 'maskfactory', {'mayor': A('smirk', at=[0, 0, 2], do=[D('walk', 0, .8, to=[0, 0, 4.6], face='front')])}, RAW([.7, 1.8, 14.5], [0, 4.3, 3], [.4, 1.7, 13], [0, 4.6, 4.6], f=52, S=10), [POP('THE MAYOR', 'Mayor', '#ffd21f', (.5, .08), .12, gain=.6), SF('ding', 'Mayor', .7)])
shot(60, 61, 'maskfactory', {'sam': A('angry', at=[0, 0, 5], talk=True, do=[D('point', 0, 2)], **OFF)}, C('sam', 'medium', **{'from': 'front-right'}, look=[0, .5, 0]))
SM = lambda **k: {'sam': A('strain', at=[-1.3, 0, 5], face=90, scale=.94, do=[D('pull', .1, 4)], **OFF), 'mayor': A('surprised', at=[1.0, 0, 5], face=-90, **k)}
shot(62, 64, 'maskfactory', SM(stretch=[.4, 9]), RAW([-.2, 4.7, 16.4], [-.2, 4.6, 5], [-.2, 4.7, 15], f=50, S=9), [SF('stretch', .4, 1), SF('stretch', 'pulled', 1), {'shake': .04, 'at': .4, 'sfx': False}])
shot(65, 65, 'maskfactory', {'mayor': A('bored', at=[0, 0, 5], stretch=[0, .12])}, C('mayor', 'close', look=[0, .3, 0]), [SF('boing', .12, .8)])
shot(66, 68, 'maskfactory', {'mayor': A('sad', at=[0, 0, 5], talk=['start', 'mask'], do=[D('look', 'whispered', 1.2, yaw=0, down=.3)])}, C('mayor', 'medium', look=[0, .5, 0]), [])
shot(69, 70, 'maskfactory', {'mayor': A('touched', at=[0, 0, 5], talk=True, blink=False)}, C('mayor', 'close', look=[0, .2, 0]), [SF('thud', 'real', .5)])
KIDS = {'girl': A('laugh', at=[-3.0, 0, 6.6], face=65, scale=.82, do=[D('laugh', 0, 4)]), 'boy': A('laugh', at=[3.0, 0, 6.6], face=-65, scale=.82, do=[D('point', 0, 1), D('laugh', 1, 4)]), 'bully': A('laugh', at=[-1.7, 0, 3.6], face=25, scale=.86, do=[D('point', 0, 2)]), 'kid': A('laugh', at=[1.7, 0, 3.6], face=-25, scale=.86, do=[D('laugh', 0, 4)])}
shot(71, 72, 'school', {**KIDS, 'youngmayor': A('cry', at=[0, 0, 8.2], scale=.74, do=[D('look', 0, 3, yaw=0, down=.25)])}, RAW([.5, 4.0, 20], [0, 3.7, 6], [.2, 3.7, 17.5], f=48, S=10), [SF('laughs', 0, .9), ST('broken', 'laughed+0.3', [.5, .1], .16, gain=.4)], masks=False, mood='overcast')
shot(73, 74, 'maskfactory', {'mayor': A('evil', at=[0, 0, 4], talk=True, do=[D('cheer', 'everybody', 1.4, sfx=False)])}, RAW([.6, 3.4, 16.5], [0, 5.2, 0], [.3, 3.0, 15], [0, 5.6, 0], f=58, S=13), [SF('riser', 0, .5), SF('boom_low', 'everybody', .6)])
# ---------------------------------------------------------------- the square
shot(75, 77, 'plaza', {'sam': A('scared', at=[1.8, 0, 7.4], scale=.86, do=[D('slide', 0, 1.3, to=[0, 0, 9.4]), D('tremble', 0, 2)], **OFF), 'cop': A('smile', at=[-.4, 0, 7.4], face=60, do=[D('walk', 0, 1.3, to=[-2.2, 0, 9.4], face=60), GRAB()]), 'cop2': A('smile', at=[4.0, 0, 7.4], face=-60, do=[D('walk', 0, 1.3, to=[2.2, 0, 9.4], face=-60), GRAB()])}, RAW([1.2, 4.2, 23.5], [.6, 3.9, 7], [.6, 4.2, 22], f=50, S=12), [SF('siren', 0, .4)])
shot(78, 79, 'plaza', {'cop': A('smile', at=[0, 0, 8], hold={'type': 'facemask', 'scale': 1}, do=[D('pose', 0, 9, fade=.01, pose={'aR': [-1.5, .5, 0]}), D('walk', 0, 1.2, to=[0, 0, 10])])}, RAW([.5, 4.0, 19], [0, 4.0, 8], [.2, 4.0, 17.6], f=44, S=9), [{'glint': [0, 4, 11], 'at': 'mask'}, SF('alert', 'new', .4)])
TOWNV = dict(extras={'crowd': {'n': 35, 'rows': 5, 'center': [0, 0, 4], 'yaw': 0, 'spacing': 2.7}})
shot(80, 81, 'plaza', {'sam': A('scared', at=[0, 0, 13], face=180, scale=.86, **OFF)}, RAW([1.0, 6.4, 23.5], [0, 3.9, 4], [.6, 6.0, 22], f=54, S=16), [], **TOWNV)
shot(82, 83, 'plaza', {'mom': A('smile', at=[1.3, 0, 6.6])}, RAW([-3.6, 5.2, 18.5], [-2.4, 4.3, 4], [1.2, 4.9, 16], [1.2, 4.4, 6], f=46, S=11), [], extras={'crowd': {'n': 28, 'rows': 4, 'center': [-.4, 0, 3.6], 'yaw': 0, 'spacing': 2.7}})
shot(84, 85, 'plaza', {'mom': A('smile', at=[0, 0, 7], face=-12, do=[TAP(0, 1.5)])}, C('mom', 'medium', look=[0, .6, 0]), [SF('boop', .35, 1), SF('boop', 'Twice+0.3', .8), ST('heart', 'Twice', [.8, .15], .17, sfx='pop_small')], extras=CR(14, 1))
shot(86, 87, 'plaza', {'sam': A('thinking', at=[0, 0, 9], **OFF)}, C('sam', 'medium', look=[0, .5, 0], **{'from': 'front-left'}))
shot(88, 89, 'plaza', {'sam': A('surprised', at=[0, 0, 9], do=[X('smirk', 'knew')], **OFF)}, C('sam', 'close', look=[0, .5, 0], move='zoom-in'), [SF('ding', 'Suddenly', .9)])
shot(90, 92, 'plaza', {'sam': A('strain', at=[0, 0, 9], do=[D('pose', 0, .75, pose={'aR': [-2.45, .4, 0], 'aL': [-2.45, -.4, 0], 'neck': [.3, 0, 0]}), X('crossed', 'silliest'), D('pose', 'silliest', 9, pose={'aR': [-2.0, -.75, 0], 'aL': [-2.0, .75, 0], 'neck': [0, 0, .22]})], **OFF)}, C('sam', 'medium', look=[0, .6, 0]), [SF('boing', 'silliest', .9)])
shot(93, 93, 'plaza', {'sam': A('crossed', at=[0, 0, 9], do=[D('headshake', 0, 1)], **OFF)}, C('sam', 'close', look=[0, .4, 0]), [SF('boop', 0, .8)])
shot(94, 94, 'plaza', {'sam': A('silly', at=[0, 0, 9], do=[D('dance', 0, 2)], **OFF)}, C('sam', 'close', look=[0, .5, 0], dutch=8), [SF('boing', 'Tongue', .7)])
shot(95, 96, 'plaza', {'girl': A('laugh', at=[0, 0, 7], do=[D('laugh', 'giggled-0.3', 2)])}, C('girl', 'medium', look=[0, .5, 0]), [SF('giggle', 'Somebody+0.2', 1)], extras=CR(14, 1))
shot(97, 97, 'plaza', {'girl': A('gap', at=[0, 0, 7], facemask={'crack': .05}, do=[D('laugh', .3, 2)])}, C('girl', 'close', look=[0, .1, 0]), [SF('crack', .05, 1.1), {'punch': .1, 'at': .05}], extras=CR(14, 1))
shot(98, 99, 'plaza', {'chef': A('laugh', at=[0, 0, 7], do=[D('laugh', 0, 3)])}, C('chef', 'medium', look=[0, 1.0, 0]), [SF('manlaugh', 0, 1)], extras=CR(14, 1))
shot(100, 100, 'plaza', {'chef': A('laugh', at=[0, 0, 7], facemask={'crack': .05}, do=[D('laugh', 0, 3)])}, C('chef', 'close', look=[0, .3, 0]), [SF('crack', .05, 1.1), {'punch': .1, 'at': .05}], extras=CR(14, 1))
shot(101, 101, 'plaza', {'cop': A('laugh', at=[-2.8, 0, 9.4], facemask={'crack': .35}, do=[D('laugh', 0, 3)]), 'cop2': A('laugh', at=[2.8, 0, 9.4], facemask={'crack': .6}, do=[D('laugh', 0, 3)])}, RAW([.6, 5.4, 22], [0, 4.0, 5], [.3, 5.2, 20.5], f=54, S=14), [SF('laughs', 0, 1), SF('crack', .2, .8), SF('crack', .45, .8), SF('shatter', .6, .7)], extras={'crowd': {'n': 28, 'rows': 4, 'center': [0, 0, 5], 'yaw': 0, 'spacing': 2.7, 'crack': .1, 'spread': .8, 'expr': 'laugh', 'do': [{'do': 'laugh', 'at': 0, 'dur': 5}]}})
shot(102, 103, 'plaza', {'sam': A('laugh', at=[0, 0, 8.6], do=[D('cheer', 0, 3, sfx=False)], **OFF)}, RAW([1.0, 2.6, 19.5], [0, 6.0, 5], [.5, 2.4, 18.5], [0, 6.6, 5], f=60, S=15), [SF('laughs', 0, .6), SF('clatter', .5, .7), SF('clatter', 1.1, .7)], props=[PR('maskrain', [0, 0, 5], start=-.7, loop=True, n=60)], masks=False)
shot(104, 105, 'suburb', {'mom': A('happy', at=[0, .3, 3.6], face=0, do=[X('smile', 'freckles')], **OFF)}, C('mom', 'close', look=[0, .2, 0]), [SF('sparkle', 'freckles', .9)], masks=False, mood='golden')
shot(106, 106, 'suburb', {'mom': A('proud', at=[-1.0, .3, 3.6], face=70, do=[D('hug', 0, 3)]), 'sam': A('happy', at=[.95, .3, 3.6], face=-80, scale=.86, do=[D('hug', 0, 3)])}, C([0, 4.0, 3.6], 'full', fov=40), [ST('heart', 0, [.8, .13], .17, sfx='pop_small')], masks=False, mood='golden')
shot(107, 108, 'plaza', {'mayor': A('sad', at=[0, 0, 8], do=[D('hideface', .2, 9)])}, RAW([.6, 4.3, 20.5], [0, 4.4, 6], [.3, 4.2, 18], f=48, S=10), [], extras=CR(14, 0), masks=False)
shot(109, 110, 'plaza', {'mayor': A('cry', at=[0, 0, 8], do=[D('hideface', 0, 9, fade=.01)])}, C('mayor', 'medium', look=[0, .9, 0]), [], extras=CR(14, 0, expr='calm'), masks=False)
shot(111, 112, 'plaza', {'tiny': A('smile', at=[-1.6, 0, 9], face=55, scale=.66, do=[D('walk', 0, .7, to=[-1.1, 0, 9], face=55)]), 'mayor': A('sad', at=[1.5, 0, 8], face=-45, do=[D('hideface', 0, .9, fade=.05)])}, RAW([0, 4.1, 21], [.1, 4.2, 8], [0, 4.0, 20], f=48, S=10), [], masks=False)
shot(113, 114, 'plaza', {'tiny': A('grin', at=[-1.1, 0, 9], face=45, scale=.66, talk=True, do=[D('pose', 0, 3, pose={'aR': [-1.25, .1, 0]})]), 'mayor': A('surprised', at=[1.5, 0, 8], face=-40, do=[X('touched', 'meet')])}, RAW([0, 4.0, 19.6], [.1, 4.2, 8], [0, 4.0, 18.4], f=48, S=9), [ST('heart', 'meet', [.45, .14], .17, sfx='pop_small')], masks=False)
shot(115, 117, 'plaza', {**ppl(['worker', 'girl', 'mom', 'grandma', 'mailman'], 4.6, 2.8, 'grin', dz=0), 'odd': A('happy', at=[-2.8, 0, 9]), 'tiny': A('gap', at=[0, 0, 9.4], scale=.68), 'mayor': A('happy', at=[2.8, 0, 9])}, RAW([-2.4, 6.0, 24], [-1.2, 4.0, 6], [1.8, 5.8, 22.5], [1.0, 4.0, 6], f=52, S=13), [SF('cheer', 'different', .5)], masks=False, extras={'walkers': 3})
shot(118, 119, 'bedroom', {'sam': A('sleepy', spot='bed', do=[D('stretch', 'woke', 1)])}, C('sam', 'full', angle='top'), [SF('day_chime', 0, .4)], masks=False)
shot(120, 121, 'bedroom', {'sam': A('surprised', at=[-2.0, 0, 6.2], face=165, scale=.86, facex=['doodle']), 'samm': A('surprised', at=[.2, 0, .6], face=-8, facex=['doodle'], do=[X('shock', 'face')])}, RAW([-.9, 4.5, 12.0], [.1, 4.1, 1], [-.6, 4.4, 10.8], f=44, S=8), [SF('gasp_hit', 'face', .4), SF('boing', 'face', .6)], props=[MIR()], masks=False)
shot(122, 124, 'bedroom', {'sam': A('bored', at=[1.3, 0, 5.4], face=-8, scale=.92, facex=['doodle'], do=[X('laugh', 'on+0.4')]), 'mom': A('laugh', at=[-1.5, 0, 5], face=20, hold={'type': 'marker'}, do=[D('laugh', 0, 4)])}, RAW([.1, 4.6, 15.4], [-.1, 4.4, 5], [0, 4.6, 14.6], f=52, S=9), [SF('sparkle', 'mustache', .7), SF('giggle', 'on+0.3', .6)], masks=False, out='fade')
story = {
  'title': 'In This World, Everyone Has The Same Face', 'fps': 30, 'width': 720, 'height': 1280, 'tail': 1.5,
  'style': {'caption': {'preset': 'bold'}, 'masks': True},
  'cast': {
    'sam': {'preset': 'hero'}, 'samm': {'preset': 'hero'}, 'mom': {'preset': 'mom', 'skin': '#eab98e', 'extras': ['bigfreckles', 'lashes']}, 'dad': {'preset': 'dad', 'beard': None, 'skin': '#c58c5c'},
    'grandma': {'preset': 'grandma', 'skin': '#d9a47c'}, 'neighbor': {'skin': '#8a5a36', 'top': 'tee', 'shirt': '#2b7bf0', 'shirtDesign': 'stripe', 'pants': '#2b3a55', 'hair': 'short', 'hairColor': '#1b120c'},
    'mom2': {'skin': '#a5714a', 'top': 'sweater', 'shirt': '#ff7a3a', 'pants': '#33384a', 'hair': 'curly', 'hairColor': '#2a1810', 'extras': ['lashes']},
    'girl': {'preset': 'girl', 'skin': '#c58c5c', 'extras': ['blush']}, 'tiny': {'preset': 'sister', 'skin': '#f1c9a5', 'extras': ['blush', 'freckles']}, 'chef': {'preset': 'chef', 'skin': '#8a5a36'}, 'teacher': {'preset': 'teacher', 'hair': 'bun', 'skin': '#d9a47c'},
    'worker': {'preset': 'worker', 'skin': '#5e3b24'}, 'mailman': {'skin': '#e9b98f', 'top': 'shirt', 'shirt': '#5a9be0', 'pants': '#24407a', 'hat': 'cap', 'hatColor': '#24407a', 'satchel': True, 'hair': 'short', 'hairColor': '#b8412a', 'extras': ['freckles']},
    'odd': {'skin': '#c58c5c', 'top': 'plaid', 'shirt': '#f2b430', 'third': '#8a5a10', 'accent': '#fff2c0', 'pants': '#3a3d44', 'hair': 'spiky', 'hairColor': '#b8412a', 'extras': ['freckles']},
    'cop': {'preset': 'cop', 'shirt': '#eef2fa', 'pants': '#24407a', 'hatColor': '#24407a', 'shirtDesign': 'guard:FACE', 'accent': '#e8352e', 'extras': [], 'skin': '#c58c5c'}, 'cop2': {'preset': 'cop', 'shirt': '#eef2fa', 'pants': '#24407a', 'hatColor': '#24407a', 'shirtDesign': 'guard:FACE', 'accent': '#e8352e', 'extras': [], 'skin': '#e9b98f'},
    'mayor': {'skin': '#f7c795', 'top': 'suit', 'shirt': '#1f8a6a', 'accent': '#f2c230', 'pants': '#14503e', 'hat': 'top', 'hatColor': '#14503e', 'hair': 'short', 'hairColor': '#2a160a', 'shoes': '#111111', 'facemask': False, 'townface': True, 'extras': []},
    'youngmayor': {'skin': '#f7c795', 'top': 'sweater', 'shirt': '#1f8a6a', 'pants': '#14503e', 'hair': 'short', 'hairColor': '#2a160a', 'facemask': False, 'townface': True, 'extras': []}},
  'music': [{'at': 'c0', 'mood': 'mystery'}, {'at': 'c8', 'mood': 'funny'}, {'at': 'c23', 'mood': 'mystery'}, {'at': 'c27', 'mood': 'funny'}, {'at': 'c41', 'mood': 'chase'}, {'at': 'c45', 'mood': 'spooky'}, {'at': 'c60', 'mood': 'tension'}, {'at': 'c65', 'mood': 'sad'}, {'at': 'c75', 'mood': 'tension'}, {'at': 'c86', 'mood': 'calm', 'gain': .6}, {'at': 'c90', 'mood': 'funny'}, {'at': 'c101', 'mood': 'happy'}, {'at': 'c107', 'mood': 'sad'}, {'at': 'c113', 'mood': 'wonder'}, {'at': 'c118', 'mood': 'funny'}],
  'shots': shots}
json.dump(story, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'story.json'), 'w'), indent=1)
print(len(shots), 'shots')
