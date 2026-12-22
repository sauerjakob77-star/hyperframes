"""Writes story.json for "Everyone Has A Timer"."""
import json, os
shots = []
def shot(a, b, set_, cast=None, cam=None, fx=None, **k):
    s = {'c': [a, b], 'set': set_}
    if set_ == 'plaza': s['setOpts'] = {'open': True}
    if set_ in ('suburb', 'school', 'plaza', 'park', 'depot'): s['extras'] = {'walkers': 0}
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

RAT = lambda *refs: [SF('key_twist', r, .9) for r in refs]
FROZ = lambda **k: {'frozen': True, **k}
def ppl(names, z=5, gap=2.9, expr='happy', y=0, **k): return {n: A(expr, at=[(i - (len(names) - 1) / 2) * gap, y, z + (i % 2) * .8], **k) for i, n in enumerate(names)}
# ---------------------------------------------------------------- the rule
shot(0, 1, 'plaza', {**ppl(['girl', 'neighbor', 'mom2'], 6.5, 3.3), 'kid': A('grin', at=[0, 0, 9.4], do=[D('wave', 0, 2)])}, RAW([1.6, 4.4, 23.5], [0, 4.3, 6], [.8, 4.2, 21], f=52, S=12), [SF('roll', 0, .35)], extras={'walkers': 5})
shot(2, 3, 'plaza', {'neighbor': A('smile', at=[0, 0, 6.5], do=[D('look', .1, 1.4, yaw=0, down=-.35)])}, C('neighbor', 'medium', look=[0, 1.1, 0]), [SF('tick', 'timer', 1), SF('tick', 'timer+0.4', 1)], extras={'walkers': 3})
shot(4, 6, 'suburb', {'neighbor': A('scared', at=[-4, .3, 3.6], timer={'v': 1.45}, frozen=1.45, do=[D('run', 0, 1.6, to=[.4, .3, 3.6], face=35)])}, RAW([1.4, 4.0, 15.5], [.0, 3.9, 3.6], [.6, 3.8, 12.6], f=50, S=9), [SF('tick', .45, 1.3), SF('freeze', 1.45, .9), {'shake': .05, 'at': 1.45, 'sfx': False}])
shot(7, 7, 'suburb', {'neighbor': FROZ(expr='shock', at=[0, .3, 3.6], face=20)}, C('neighbor', 'medium', **{'from': 'front-left'}, look=[0, .9, 0]), [SF('bell', 0, .5)])
VAN = lambda x0, x1, at=0, dur=1.2, z=9, **k: PR('van', [x0, 0, z], move={'to': [x1, 0, z], 'at': at, 'dur': dur}, **k)
shot(8, 9, 'suburb', {'neighbor': FROZ(expr='shock', at=[5.2, .3, 3.6], face=0)}, RAW([1.0, 3.4, 27], [.4, 3.8, 6], [.4, 3.4, 26], f=56, S=15), [SF('truck_drive', 0, .35), SF('tyre_stop', .35, .55)], props=[VAN(-22, -2.4, 0, 1.35)])
shot(10, 11, 'suburb', {'neighbor': FROZ(expr='shock', at=[4.6, .3, 6.6], face=0, do=[D('slide', .2, 1.6, to=[-1.4, .3, 6.6])]), 'man1': A('blank', at=[7.2, .3, 6.6], face=-90, timer=False, do=[D('walk', .2, 1.6, to=[1.2, .3, 6.6], face=-90), D('reach', 0, 4, both=True)]), 'girl': A('scared', at=[6.6, .3, 2.6], face=-30, do=[D('tremble', 0, 3)])}, RAW([5.0, 3.8, 24], [.4, 3.8, 6], [3.6, 3.8, 22.5], f=56, S=13), [], props=[PR('van', [-6.4, 0, 6.6], yaw=180, open=True, drive=0)])
# ---------------------------------------------------------------- nobody wastes a second
shot(12, 13, 'plaza', {'mom2': A('scared', at=[-3, 0, 7], do=[D('run', 0, 1.7, to=[3.6, 0, 7])]), 'worker': A('strain', at=[5, 0, 4.6], do=[D('run', 0, 1.7, to=[-3, 0, 4.6])]), 'chef': A('shock', at=[-6, 0, 9.8], do=[D('run', .2, 1.7, to=[.4, 0, 9.8])])}, RAW([0, 4.2, 23], [0, 4.0, 5], [0, 4.0, 21], f=52, S=13), [SF('whoosh', .3, .5)])
shot(14, 15, 'school', {'kid': A('strain', at=[-2.4, 0, 12], do=[D('run', 0, 1.3, to=[-1.6, 0, -2], face='back')]), 'girl': A('strain', at=[.6, 0, 13.5], do=[D('run', 0, 1.3, to=[.2, 0, -1], face='back')]), 'boy': A('strain', at=[3.4, 0, 12.4], do=[D('run', 0, 1.3, to=[2, 0, -2], face='back')])}, RAW([1, 4.6, 24], [0, 5.2, 0], [.6, 4.4, 20], f=56, S=15), [SF('whoosh', 0, .5)])
shot(16, 17, 'park', {'bride': A('laugh', at=[-1.5, 0, 6], face=25), 'groom': A('happy', at=[1.5, 0, 6], face=-25, do=[D('run', 'nine+0.35', .7, to=[9, 0, 10])]), 'priest': A('talk', at=[0, 0, 3.6], talk=True)}, RAW([.6, 4.0, 17.5], [0, 4.4, 5], [.4, 3.9, 16], f=52, S=11), [POP('9 SECONDS', 'nine', size=.11), SF('bell', 0, .35)], props=[PR('arch', [0, 0, 5.4])])
shots[-1]['cast']['bride']['do'] = [D('run', 'nine+0.3', .75, to=[7.5, 0, 10])]
shot(18, 20, 'kitchen', {'grandpa': A('proud', at=[0, 0, 4.6], hold={'type': 'soup'}, do=[D('pose', 0, 4, pose={'aR': [-.95, .42, 0], 'neck': [.16, 0, .04]}, fade=.05), X('love', 'straw')])}, C('grandpa', 'medium', look=[0, .5, 0]), [SF('boop', 'straw', .6)])
# ---------------------------------------------------------------- sam
shot(21, 22, 'suburb', {'sam': A('smile', at=[0, .3, 3.6], do=[D('wave', .3, 1.2)])}, C('sam', 'medium', **{'from': 'front-right'}, look=[0, .3, 0]))
shot(23, 25, 'plaza', {'girl': A('surprised', at=[-2.8, 0, 5], face=35), 'sam': A('embarrassed', at=[0, 0, 6.8], do=[D('shrug', 'no', 1)]), 'boy': A('confused', at=[2.8, 0, 5], face=-35)}, RAW([.6, 4.4, 21], [0, 4.2, 6.5], [.3, 4.3, 19.4], f=52, S=11), [ST('no', 'no', [.5, .13], .18)])
shot(26, 27, 'clinic', {'sam': A('worried', at=[-1.2, 0, 2.6], face=20, scale=.72), 'doctor': A('confused', at=[1.7, 0, 2.2], face=-35, do=[D('look', 0, .7, yaw=.1, down=.2), D('shrug', .7, .9)])}, C(['sam', 'doctor'], 'full', look=[0, 1.0, 0]), [ST('question', 'twice', [.28, .2], .2)])
KEYCAM = lambda at, s=1: RAW([at[0] + .9, at[1] + 3.75, at[2] + 6.2], [at[0], at[1] + 2.75, at[2]], [at[0] + .5, at[1] + 3.6, at[2] + 5.3], f=40, S=3)
shot(28, 30, 'suburb', {'sam': A('smile', at=[0, .3, 3.6], do=[{'eyes': 'down', 'at': 0}])}, KEYCAM([0, .3, 3.6]), [SF('sparkle', 'brass', .7), {'glint': [0, 3.4, 4.4], 'at': 'brass', 'sfx': False}])
shot(31, 32, 'living_room', {'sam': A('calm', at=[0, 0, 2], do=[{'eyes': 'down', 'at': 0}])}, C('sam', 'close', look=[0, -.9, 0]))
shot(33, 34, 'living_room', {'grandpa': A('worried', at=[-1.5, 0, 2.2], face=40, talk=['start', 'Grandpa'], do=[D('point', 0, 2)]), 'sam': A('thinking', at=[2.0, 0, 2.2], face=-35, scale=.86)}, C(['grandpa', 'sam'], 'full', look=[0, .9, 0]))
shot(35, 36, 'living_room', {'grandpa': A('smirk', at=[-1.5, 0, 2.2], face=15, talk=True)}, C('grandpa', 'medium', look=[0, .9, 0]))
shot(37, 39, 'living_room', {'grandpa': A('happy', at=[-1.3, 0, 2.2], face=15, hold={'type': 'soup'}, timer={'v': 1.45}, frozen=1.45, do=[D('pose', 0, 4, pose={'aR': [-.95, .42, 0], 'neck': [.1, 0, .04]}, fade=.05), X('shock', .9)]), 'sam': A('shock', at=[2.4, 0, 1.6], face=-40, scale=.86, do=[X('terrified', 'zero')])}, C(['grandpa', 'sam'], 'full', look=[0, .9, 0], amount=.16), [SF('tick', .45, 1.3), SF('freeze', 1.45, .9)])
shot(40, 42, 'suburb', {'grandpa': FROZ(expr='shock', at=[3.6, .3, 6.6], face=0, hold={'type': 'soup', 'pose': False}, do=[D('pose', 0, 9, pose={'aR': [-.95, .42, 0]}), D('slide', .1, 1.5, to=[-1.4, .3, 6.6])]), 'man1': A('blank', at=[6.2, .3, 6.6], face=-90, timer=False, do=[D('walk', .1, 1.5, to=[1.2, .3, 6.6], face=-90), D('reach', 0, 4, both=True)]), 'sam': A('cry', at=[5.4, .3, 10.2], face=-150, scale=.86, do=[D('reach', .4, 3)])}, RAW([4.0, 3.6, 22], [.4, 3.4, 6], [2.6, 3.6, 20], f=54, S=12), [SF('car_door', 0, .7), SF('tyre_long', .35, .45)], props=[PR('van', [-6.4, 0, 6.6], yaw=180, open=True, drive=0)])
# ---------------------------------------------------------------- ten minutes
shot(43, 46, 'plaza', {**ppl(['mom2', 'neighbor', 'girl'], 6.2, 3.3, 'smile', do=[X('shock', 'timer')]), 'kid': A('smile', at=[-1.7, 0, 9], do=[X('shock', 'timer')]), 'chef': A('smile', at=[1.7, 0, 9], do=[X('shock', 'timer')])}, RAW([-2.0, 4.8, 24], [0, 4.5, 6], [-.6, 4.6, 21.5], f=52, S=12), [SF('roll', 'timer', .8), SF('bell', 'jumped', .7)], timerAll={'set': [['timer', 600, .85]]}, extras={'walkers': 3})
shot(47, 49, 'plaza', {'neighbor': A('shock', at=[0, 0, 7], do=[D('look', 0, 2, yaw=0, down=-.4)])}, C('neighbor', 'medium', look=[0, 1.3, 0], move='zoom-in'), [POP('10 MINUTES', 'Ten', '#ffd21f', (.5, .09), .12, gain=.6), SF('tick', 0, 1.2), SF('tick', .5, 1.2)], timerAll=599)
shot(50, 50, 'plaza', {n: A('terrified', at=[x, 0, z], do=[D('panic', 0, 2), D('run', .1, 1.2, to=[x * 1.7, 0, z + 3])]) for n, x, z in [('mom2', -3, 6), ('chef', 0, 5), ('girl', 3, 6.4), ('kid', -1.4, 8.4), ('worker', 1.8, 8.6)]}, RAW([0, 4.6, 22], [0, 4.0, 6], [0, 4.2, 20], f=54, S=13), [SF('crowd_gasp', 0, .7), {'shake': .06, 'at': 0, 'sfx': False}], timerAll=590)
shot(51, 52, 'suburb', {'mom': A('worried', at=[-.9, .3, 3.6], face=75, timer=560, do=[D('hug', .1, 3)]), 'sam': A('worried', at=[1.0, .3, 3.6], face=-90, scale=.86, do=[D('hug', .1, 3)])}, C([0, 4.0, 3.6], 'full', fov=40), [ST('heart', 'hugged', [.82, .14], .18, sfx='pop_small')])
shot(53, 54, 'suburb', {'mom': A('sad', at=[0, .3, 3.6], timer=556, talk=['start', 'she']), }, C('mom', 'close', **{'from': 'front-right'}, look=[0, .5, 0]))
shot(55, 56, 'suburb', {'sam': A('determined', at=[-5, 0, 10.5], do=[D('run', 0, 1.3, to=[-1.8, 0, 10.5])])}, RAW([-1, 3.6, 24.5], [-.2, 3.5, 9], [-.6, 3.6, 24], [.6, 3.5, 9], f=60, S=13), [SF('truck_drive', 0, .4), SF('tyre_corner', .15, .5)], props=[VAN(1.8, 7.5, .1, 1.5, 7.5)])
shot(57, 59, 'depot', {'sam': A('determined', at=[1.6, 0, 15], face='back', do=[D('run', 0, 1.6, to=[.8, 0, 6], face='back')])}, RAW([4, 3.0, 25], [0, 6, -8], [1.6, 3.4, 25.5], [0, 10.5, -14], f=60, S=26), [SF('bell', 'giant', .8), SF('riser', 0, .5)], props=[PR('van', [3.0, 0, -6], yaw=90, move={'to': [0, 0, -17], 'at': 0, 'dur': 1.5})], mood='day')
# ---------------------------------------------------------------- the warehouse
ROW = lambda n=26, z=-2, **k: {'crowd': {'n': n, 'rows': max(1, n // 7), 'center': [0, 0, z], 'yaw': 0, 'spacing': 2.9, 'frozen': True, **k}}
shot(60, 61, 'warehouse', {'sam': A('shock', at=[0, 0, 11], face='back', do=[D('walk', 0, 1.0, to=[0, 0, 9.4], face='back')])}, RAW([1.0, 4.4, 19.5], [0, 5.4, -4], [.7, 5.4, 19.8], [0, 6.0, -10], f=60, S=16), [SF('boom_low', 0, .6)], extras=ROW(28, 2))
shot(62, 63, 'warehouse', None, RAW([-9, 10, 13], [0, 3.4, -10], [6, 12, 14], [0, 3.6, -14], f=58, S=26), [], extras=ROW(35, 4))
shot(64, 64, 'warehouse', {'nurse': FROZ(expr='shock', at=[0, 0, 5])}, C('nurse', 'medium', look=[0, .9, 0], **{'from': 'front-left'}), [SF('freeze', 0, .5)], extras=ROW(14, -1))
GP = [0, 0, 5]
SOUPF = dict(hold={'type': 'soup', 'pose': False}, do=[D('pose', 0, 9, pose={'aR': [-.95, .42, 0], 'neck': [.1, 0, .04]}, fade=.05)])
shot(65, 65, 'warehouse', {'grandpa': FROZ(expr='shock', at=GP, face=0, **SOUPF)}, C('grandpa', 'medium', look=[0, .7, 0]), [ST('broken', 'Grandpa', [.83, .14], .18, gain=.45)], extras=ROW(14, -1))
shot(66, 67, 'warehouse', {'grandpa': FROZ(expr='shock', at=GP, face=0, **SOUPF), 'sam': A('worried', at=[5, 0, 8.5], scale=.86, do=[D('run', 0, .95, to=[2.4, 0, 1.6], face=-60)])}, RAW([3.4, 4.4, 16.5], [.8, 3.8, 4], [4.2, 4.2, 15], f=50, S=10), [], extras=ROW(10, -4))
shot(68, 69, 'warehouse', {'sam': A('shock', at=[0, 0, 1], scale=.86, do=[{'eyes': 'down', 'at': 0}])}, C('sam', 'close'), [ST('exclaim', 0, [.82, .16], .2)], extras=ROW(10, -5))
BACK = lambda z0, z1: RAW([1.2, 4.0, 5 - z0], [0, 3.2, 5], [.35, 3.4, 5 - z1], f=42, S=5)
shot(70, 73, 'warehouse', {'grandpa': FROZ(expr='shock', at=GP, face=0, keyhole=True)}, BACK(9.5, 3.9), [SF('riser', 0, .6), {'glint': [0, 3.4, 4.3], 'at': 'keyhole'}])
shot(74, 75, 'warehouse', {'sam': A('surprised', at=[0, 0, 1], scale=.86, do=[X('grin', 'gone')])}, C('sam', 'close', **{'from': 'front-right'}), [], extras=ROW(10, -5))
shot(76, 77, 'warehouse', {'sam': A('determined', at=[0, 0, 1], scale=.86, nokey=0)}, RAW([.6, 4.2, 10], [0, 3.7, 1], [.4, 4.1, 9], f=46, S=6), [SF('key_turn', 'winding', .8)], extras=ROW(10, -5), props=[PR('key', [0, 1.5, 3.6], scale=1.5, spin=4)])
KG = [0, 0, 2]
shot(78, 79, 'warehouse', {'sam': A('shock', at=[-1.7, 0, 9], face=0, scale=.86, do=[X('scared', 'voice'), {'eyes': 'left', 'at': 'voice'}]), 'king': A('evil', at=[2.4, 0, 3], face=0)}, RAW([-.2, 3.8, 22], [.3, 4.3, 4], [0, 3.8, 20.5], f=48, S=12), [SF('boom_low', 0, .8)], extras=ROW(14, -4))
shot(80, 82, 'warehouse', {'king': A('smirk', at=[0, 0, 0], do=[D('walk', 0, 1.5, to=[0, 0, 5], face='front'), X('evil', 'dark')])}, RAW([.8, 1.6, 15.5], [0, 4.2, 3], [.5, 1.5, 13], [0, 4.6, 5], f=50, S=10), [POP('CLOCK KING', 'Clock', '#ffd21f', (.5, .08), .12, gain=.6), SF('bell', 'Clock', .7)], extras=ROW(14, -5))
shot(83, 85, 'warehouse', {'king': A('proud', at=[-1.9, 0, 4.4], face=10, talk=True, do=[D('point', 'key', 1.3, dir='left')])}, RAW([1.0, 4.0, 19.5], [.2, 4.1, 4], [.7, 3.9, 18.4], f=52, S=11), [SF('cash', 'key', .5)], props=[PR('keyheap', [2.4, 0, 5.4], scale=1.0)], extras=ROW(14, -5))
shot(86, 87, 'warehouse', {'king': A('evil', at=KG, talk=True)}, C('king', 'close', angle='low', look=[0, .4, 0]), [], extras=ROW(10, -5))
shot(88, 89, 'warehouse', {'king': A('laugh', at=KG, talk=True, do=[D('laugh', 'whatever', 2)])}, C('king', 'cowboy', angle='low', look=[0, .8, 0]), [], extras=ROW(14, -5))
shot(90, 91, 'warehouse', {'sam': A('worried', at=[0, 0, 6], do=[X('scared', 'mine'), {'eyes': 'down', 'at': 0}])}, KEYCAM([0, 0, 6]), [{'glint': [0, 3.3, 6.8], 'at': 'saw'}, SF('gasp_hit', 'mine', .4)], extras=ROW(10, -4))
shot(92, 92, 'warehouse', {'king': A('furious', at=KG, talk=True, do=[D('reach', 0, 2, both=True)])}, C('king', 'medium', angle='low', dutch=6, look=[0, .3, 0]), [{'punch': .1, 'at': 0}], extras=ROW(10, -5))
shot(93, 94, 'warehouse', {'king': A('furious', at=[0, 0, -3], do=[D('run', 0, 1.0, to=[0, 0, 5], face='front')])}, RAW([.6, 2.6, 17], [0, 4.0, 0], [.4, 2.6, 14.5], [0, 4.2, 4], f=50, S=10), [], extras=ROW(14, -7, aisle=True))
shot(95, 95, 'warehouse', {'sam': A('terrified', at=[0, 0, 8], do=[D('tremble', 0, 2)])}, C('sam', 'medium', angle='high'), [POP('3', 'Three', '#ff4d4d', (.17, .15), .26), SF('tick', 0, 1.4)], extras=ROW(10, -4))
shot(96, 96, 'warehouse', {'king': A('furious', at=[0, 0, 1], do=[D('run', 0, .8, to=[0, 0, 5], face='front')])}, C([0, 4.4, 5], 'medium', move='static'), [POP('2', 'Two', '#ff4d4d', (.17, .15), .26), SF('tick', 0, 1.4)], extras=ROW(10, -6))
shot(97, 97, 'warehouse', {'king': A('furious', at=[0, 0, 5]), }, C('king', 'extreme'), [POP('1', 'One', '#ff4d4d', (.17, .13), .26), SF('tick', 0, 1.4)], extras=ROW(10, -6))
KP = dict(do=[D('pose', 0, 9, fade=.01, pose={'lL': -1.25, 'lR': .5, 'aL': [-1.15, 0, .25], 'aR': [-1.0, 0, -.25], 'up': [.28, 0, 0], 'neck': [-.2, 0, 0]})])
shot(98, 98, 'warehouse', {'king': A('furious', at=[0, 0, 5], face=25, frozen=.12, timer=False, **KP), 'sam': A('terrified', at=[3.7, 0, 6.4], face=-50, scale=.86, do=[D('tremble', 0, 2)])}, RAW([.6, 3.6, 21], [1.6, 4.3, 5.5], [.9, 3.6, 20], f=54, S=12), [SF('freeze', .1, 1.0), {'shake': .05, 'at': .1, 'sfx': False}], extras=ROW(14, -5))
KF = dict(frozen=True, timer=False, **KP)
shot(99, 100, 'warehouse', {'king': A('furious', at=[0, 0, 5], face=25, **KF)}, RAW([9.6, 2.0, 11.2], [.7, 2.9, 6.2], [8.9, 1.7, 10.8], [.8, 2.7, 6.2], f=47, S=7), [SF('boop', 'shoe', .7)], extras=ROW(10, -5))
shot(101, 103, 'warehouse', {'king': A('furious', at=[0, 0, 5], face=10, **KF), 'sam': A('confused', at=[3.1, 0, 5.6], face=-60, scale=.86, do=[D('look', 0, 2, yaw=0, down=-.3)])}, RAW([1.6, 3.8, 17], [1.2, 4.3, 5], [1.4, 3.8, 15.8], f=48, S=11), [SF('tick', 'timer', 1.2)], extras=ROW(14, -5))
shot(104, 105, 'warehouse', {'king': A('furious', at=[0, 0, 5], face=10, frozen=True, hatoff='under', timer={'v': 0, 'from': 'under+0.12'}, **KP), }, RAW([.4, 5.2, 17], [0, 5.3, 5], [.3, 5.2, 15.6], f=46, S=9), [SF('boing', 'under', .8), SF('buzzer', 'his', .4)], extras=ROW(14, -5))
# ---------------------------------------------------------------- winding
shot(106, 109, 'warehouse', {'grandpa': FROZ(expr='shock', at=GP, face=0, windkey={'from': 'Grandpa'}, keyhole=True), 'sam': A('determined', at=[2.6, 0, 1.4], face=-40, scale=.86, nokey=0, do=[D('reach', 'put', 3)])}, RAW([-1.8, 4.4, -6.5], [.5, 3.5, 5], [-1.6, 4.1, -4.4], f=48, S=8), [SF('click', 'Grandpa', .8), SF('stamp', 'Grandpa', .4)], extras={'walkers': 0})
WK = lambda i, cam: shot(110 + i, 110 + i, 'warehouse', {'grandpa': FROZ(expr='shock', at=GP, face=0, windkey={'from': -1, 'turns': [0.02]}, keyhole=True)}, cam, RAT(0))
WK(0, RAW([2.9, 4.3, .2], [.1, 3.1, 4.6], [2.7, 4.2, .5], f=44, S=4))
WK(1, RAW([-3.2, 3.8, .4], [-.1, 3.1, 4.6], [-3.0, 3.7, .7], f=44, S=4))
shot(112, 112, 'warehouse', {'grandpa': A('shock', at=GP, face=0, frozen=[None, .3], timer={'v': 0, 'set': [[.05, 88888, .4]]})}, C('grandpa', 'medium', look=[0, .7, 0]), RAT(0) + [SF('roll', .05, .5)], extras=ROW(10, -4))
shot(113, 115, 'warehouse', {'grandpa': A('surprised', at=GP, face=0, timer=88888, talk=['Where\'s', 'soup+0.4'], do=[D('look', 1.0, .5, yaw=.45, down=.2), D('look', 1.5, .6, yaw=-.45, down=.2), X('confused', 'Where\'s'), D('shrug', 'soup', .8)])}, C('grandpa', 'medium', look=[0, .7, 0]), [ST('question', 'soup', [.82, .16], .2)], extras=ROW(10, -4))
CH = ['nurse', 'neighbor', 'girl', 'worker', 'grandpa']
shot(116, 117, 'warehouse', {n: A('happy', at=[-6 + i * 3.1, 0, 5], face=70, timer={'v': 0, 'set': [[.1 + i * .16, 40000 + i * 9111, .35]]}, windkey={'spin': 5}, do=[D('reach', 0, 3, both=True)]) for i, n in enumerate(CH)}, RAW([-3.0, 5.2, 22], [.2, 4.2, 5], [2.0, 4.8, 21.5], f=58, S=14), RAT(0, .35, .7, 1.05) + [SF('roll', .1, .5)], extras=ROW(14, -5))
for c, n, ref in [(118, 'teacher', 'teacher'), (119, 'chef', 'baker')]:
    shot(c, c, 'warehouse', {n: A('surprised', at=[0, 0, 5], face=0, frozen=[None, .22], timer={'v': 0, 'set': [[.1, 70000 + c * 77, .3]]}, do=[X('happy', .3), D('cheer', .32, 1, sfx=False)])}, C(n, 'full', look=[0, .9, 0]), RAT(0) + [SF('ding', .3, .5)], extras=ROW(10, -4))
shot(120, 122, 'suburb', {'mom': A('scared', at=[-1.1, .3, 3.6], face=10, timer={'v': 1, 'rate': 0, 'set': [['left', 95000, .35]]}, do=[D('tremble', 0, 1.6), X('happy', 'left+0.3')]), 'sam': A('strain', at=[8, .3, 2.2], scale=.86, nokey=0, do=[D('run', 0, .95, to=[1.1, .3, 2.4], face=-75), D('reach', .95, 2), X('grin', 'left+0.3')])}, RAW([1.2, 4.4, 18.5], [-.1, 4.3, 3.6], [.5, 4.3, 16], f=48, S=10), [SF('tick', 0, 1.3), SF('tick', .5, 1.4), SF('tick', 1.0, 1.5), SF('key_twist', 'left', 1), SF('sparkle', 'left+0.3', .7)], mood='golden')
# ---------------------------------------------------------------- the new world
shot(123, 126, 'plaza', {'neighbor': A('laugh', at=[-.4, 0, 9.4], face=30, timer={'v': 1.1, 'set': [[1.5, 77777, .4]]}, windkey={'from': 1.4, 'spin': 6}, frozen=[1.1, 1.75], do=[D('cheer', 0, 9, sfx=False)]), 'mom2': A('grin', at=[-3.0, 0, 7.4], face=60, do=[D('reach', 1.0, 9, both=True)]), 'girl': A('happy', at=[2.9, 0, 8.2], do=[D('cheer', 0, 9, sfx=False)]), 'chef': A('happy', at=[4.4, 0, 3.6], do=[D('cheer', 0, 9, sfx=False)]), 'grandpa': A('laugh', at=[1.0, 0, 3.8], do=[D('cheer', 0, 9, sfx=False)])}, RAW([1.4, 4.8, 24.5], [-.1, 4.5, 6.5], [-.2, 4.6, 23], f=54, S=13), [SF('freeze', 1.1, .4), SF('key_twist', 1.45, .9), SF('ding', 1.85, .5)], extras={'walkers': 3})
shot(127, 129, 'kitchen', {'mom': A('sleepy', at=[.5, 0, 5], face=35, timer={'v': 3, 'rate': 0}, do=[D('sleepy', 0, 3)]), 'sam': A('smile', at=[-3.0, 0, 4], face=60, scale=.86, nokey=0, do=[D('walk', 0, 1.0, to=[-2.3, 0, 4.6], face=60)])}, RAW([.4, 4.0, 15.2], [-.7, 4.1, 5], [.2, 4.0, 14.6], f=58, S=9), [SF('day_chime', 0, .4)])
shot(130, 131, 'kitchen', {'mom': A('surprised', at=[.7, 0, 5], face=88, timer={'v': 3, 'set': [[.35, 99999, .9]]}, windkey={'spin': 11}, do=[X('happy', 'extra')]), 'sam': A('laugh', at=[-2.6, 0, 5.2], face=85, scale=.86, nokey=0, do=[D('reach', 0, 3)])}, RAW([-.6, 4.4, 15.6], [-.7, 4.2, 5], [-.6, 4.3, 14.8], f=54, S=8), RAT(0, .3, .6, .9))
shot(132, 133, 'kitchen', {'mom': A('grin', at=[1.0, 0, 5.2], face=0, timer=99990, hold={'type': 'cup', 'color': '#e8352e'}, do=[D('pose', 0, 9, pose={'aR': [-1.5, .5, 0]}, fade=.1), D('shake', 'coffee', 9), X('laugh', 'coffee')]), 'sam': A('smirk', at=[-2.6, 0, 4.4], face=15, scale=.86, do=[D('shrug', 'coffee+0.3', .9)])}, RAW([-.4, 4.3, 16], [-.5, 4.3, 5], [-.3, 4.3, 14.8], [-.3, 4.3, 5], f=50, S=9), [SF('sparkle', 'coffee', .7)], out='fade')
story = {
  'title': 'In This World, Everyone Has A Timer', 'fps': 30, 'width': 720, 'height': 1280, 'tail': 1.5,
  'style': {'caption': {'preset': 'bold'}, 'timers': True},
  'cast': {
    'sam': {'preset': 'hero', 'timer': False, 'keynecklace': True}, 'mom': {'preset': 'mom', 'skin': '#e0ab82'}, 'grandpa': {'preset': 'grandpa', 'skin': '#d9a47c', 'shirt': '#2f8a4a'},
    'neighbor': {'skin': '#c58c5c', 'top': 'tee', 'shirt': '#2b7bf0', 'shirtDesign': 'stripe', 'pants': '#2b3a55', 'hair': 'short', 'hairColor': '#1b120c'},
    'mom2': {'skin': '#a5714a', 'top': 'sweater', 'shirt': '#ff7a3a', 'pants': '#33384a', 'hair': 'bob', 'hairColor': '#2a1810'},
    'girl': {'preset': 'girl', 'skin': '#e8b892'}, 'chef': {'preset': 'chef', 'skin': '#d9a47c'}, 'teacher': {'preset': 'teacher', 'hair': 'bun', 'skin': '#d9a47c'}, 'nurse': {'preset': 'nurse', 'skin': '#d9a47c'}, 'doctor': {'preset': 'doctor', 'skin': '#c58c5c'},
    'man1': {'skin': '#9aa4b8', 'top': 'tee', 'shirt': '#5a6478', 'shirtDesign': 'logo:TIME', 'pants': '#4a5162', 'hat': 'cap', 'hatColor': '#4a5162', 'shoes': '#23262f', 'extras': ['shades']},
    'bride': {'top': 'dress', 'shirt': '#ffffff', 'accent': '#ffe0ee', 'pants': '#ffffff', 'bottom': 'skirt', 'hair': 'long', 'hairColor': '#8a5a2b', 'hat': 'tiara', 'hatColor': '#ffffff', 'skin': '#d9a47c'},
    'groom': {'top': 'suit', 'shirt': '#23262f', 'accent': '#e8352e', 'pants': '#23262f', 'hair': 'swept', 'hairColor': '#1b120c', 'skin': '#c58c5c', 'shoes': '#111111'}, 'priest': {'preset': 'grandpa', 'top': 'robe', 'shirt': '#4a3a7a', 'pants': '#4a3a7a', 'skin': '#8a5a36'},
    'king': {'skin': '#dba67e', 'top': 'suit', 'shirt': '#5a2a8a', 'accent': '#f2c230', 'pants': '#33184f', 'shoes': '#151518', 'hat': 'clocktop', 'hatColor': '#33184f', 'cape': '#f2c230', 'extras': ['stache'], 'hair': 'swept', 'hairColor': '#e8e8ee', 'timer': False}},
  'music': [{'at': 'c0', 'mood': 'mystery'}, {'at': 'c12', 'mood': 'funny'}, {'at': 'c21', 'mood': 'calm', 'gain': .8}, {'at': 'c37', 'mood': 'sad'}, {'at': 'c43', 'mood': 'tension'}, {'at': 'c55', 'mood': 'chase'}, {'at': 'c60', 'mood': 'mystery'}, {'at': 'c78', 'mood': 'spooky'}, {'at': 'c92', 'mood': 'chase'}, {'at': 'c98', 'mood': 'calm', 'gain': 0}, {'at': 'c106', 'mood': 'wonder'}, {'at': 'c123', 'mood': 'happy'}],
  'shots': shots}
json.dump(story, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'story.json'), 'w'), indent=1)
print(len(shots), 'shots')
