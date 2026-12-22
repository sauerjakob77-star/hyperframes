"""Writes story.json for "Gravity Costs Money"."""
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
HOLD = lambda: POSE([-.8, .3, 0], [-.8, -.4, 0])
BILL = lambda **k: {'type': 'bill', 'x': .95, 'y': -.3, 'scale': .8, **k}
CR = lambda n=21, z=0, **k: {'crowd': {'n': n, 'rows': max(1, n // 7), 'center': [0, 0, z], 'yaw': 0, 'spacing': 2.8, **k}}
MAG = lambda **k: PR('magnet', [0, 24, -4], scale=1.5, **k)
FLIP = lambda at, dur=.6: {'at': at, 'dur': dur}
# ---------------------------------------------------------------- the rule
shot(0, 2, 'plaza', {'chef': A('terrified', at=[-.5, 6.7, 7], flip=176, nohat=True, do=[D('dangle', 0, 9)]), 'mom2': A('scared', at=[-.5, 0, 7.1], do=[D('armsup', 0, 9)])}, RAW([.8, 4.8, 26], [.2, 5.9, 7], [.5, 5.0, 23.5], f=54, S=13), [SF('gasp_hit', 0, .4), SF('cash', 'gravity', .8)], extras=CR(7, -1, spacing=3.4, expr='surprised'), props=[PR('gravmeter', [3.0, 0, 7.4], yaw=-12)])
shot(3, 3, 'plaza', {'mailman': A('nervous', at=[0, 0, 8], hold=BILL(at0=.25), do=[HOLD()])}, C('mailman', 'medium', look=[0, .3, 0]), [SF('stamp', .25, .9), {'shake': .05, 'at': .25, 'sfx': False}])
shot(4, 6, 'plaza', {'mailman': A('terrified', at=[0, 0, 8], flip=FLIP('fall-0.15', .45), do=[D('fly', 'fall', 1.35, to=[.8, 26, 4]), D('panic', 0, 1), D('dangle', 'fall', 9)])}, RAW([.6, 2.6, 23], [0, 4.4, 8], [.4, 2.2, 24], [.4, 11, 6], f=60, S=14), [SF('whoosh_long', 'fall', 1)], extras=CR(5, 0, spacing=4.5, expr='shock'))
shot(7, 8, 'plaza', {'rich': A('smirk', at=[-1.4, 0, 6], face=18, do=[D('stomp', 0, 9)]), 'rich2': A('proud', at=[1.5, 0, 6], face=-14, do=[D('stomp', .15, 9)])}, RAW([.5, 3.2, 18.5], [0, 3.9, 6], [.3, 3.0, 17], f=52, S=11), [SF('thud', .2, .7), SF('thud', .55, .7), SF('thud', 'stomp', .8), {'shake': .06, 'at': 'stomp', 'sfx': False}, SF('thud', 'stomp+0.35', .8)])
shot(9, 10, 'suburb', {'boy': A('strain', at=[-1.7, .3, 4], face=20, scale=.85, hold={'type': 'rock', 'pos': [.9, -.3, .8]}, do=[D('carry', 0, 9)]), 'mom2': A('strain', at=[1.5, .3, 3.6], face=-12, hold={'type': 'rock', 'pos': [.9, -.3, .8], 'scale': 1.3}, do=[D('carry', 0, 9)])}, RAW([.5, 4.0, 17], [0, 3.8, 4], [.3, 4.0, 15.6], f=50, S=10), [SF('thud', .2, .4)])
shot(11, 13, 'classroom', {'teacher': A('nervous', at=[0, .6, 1.6], do=[D('fly', .2, 1.3, to=[0, 1.9, 1.6], face='front'), D('shrug', .9, 1)])}, RAW([.7, 4.4, 9.6], [0, 4.5, 1.6], [.4, 4.5, 9.4], [0, 4.9, 1.6], f=76, S=9), [SF('stretch', .6, .6)], ropes=[{'a': ['teacher', 'hip'], 'b': [-1.2, 1.9, 2.3], 'sag': .25}, {'a': ['teacher', 'hip'], 'b': [1.2, 1.9, 2.3], 'sag': .25}], props=[PR('table', [0, 0, 2.3])])
shot(14, 16, 'plaza', None, RAW([-4.5, 1.9, 19], [-4, .2, 8], [3.5, 1.8, 17], [3.5, 0, 8], f=42, S=8), [{'glint': [1, 1, 8], 'at': 'shoes'}, SF('sparkle', 'shoes', .7)], extras=CR(14, 8, spacing=2.4))
shot(17, 17, 'plaza', {'mayor': A('smirk', at=[0, 0, 8], do=[D('point', 0, 2)])}, C('mayor', 'medium', look=[0, .5, 0]), [POP("THE LAW", 'law', '#ff4d4d', (.5, .08), .13, gain=.7), SF('stamp', 'law', .8)])
shot(18, 18, 'suburb', {'grandpa': A('cool', at=[0, .3, 4], do=[D('armscross', 0, 3)])}, C('grandpa', 'medium', look=[0, .5, 0]), [SF('boing', .2, .4)])
shot(19, 20, 'suburb', {'grandpa': A('grin', at=[0, .5, 4], do=[D('stomp', 'frying', 3)])}, RAW([2.0, 3.0, 14], [0, .6, 4], [1.0, 2.6, 12.6], [0, .3, 4], f=46, S=6), [SF('pan', 'frying+0.05', 1), SF('pan', 'pans', 1), {'shake': .06, 'at': 'pans', 'sfx': False}])
shot(21, 21, 'suburb', {'sam': A('smile', at=[0, .3, 3.6], do=[D('wave', 0, .9)])}, C('sam', 'medium', look=[0, .5, 0]))
# ---------------------------------------------------------------- one bill
shot(22, 24, 'kitchen', {'mom': A('worried', at=[-1.2, 0, 5], face=8, hold=BILL(at0=99), do=[HOLD(), {'eyes': 'down', 'at': 'one'}]), 'sam': A('worried', at=[1.8, 0, 4.7], face=-30, scale=.84)}, RAW([.4, 4.3, 15.2], [.1, 4.1, 5], [.2, 4.3, 14], f=48, S=9), [ST('money', 'pay', [.22, .13], .16, sfx='pop_small'), ST('no', 'one', [.78, .13], .16)])
shot(25, 26, 'kitchen', {'mom': A('sad', at=[0, 0, 5], hold=BILL(stamp='PAID', at0='mine'), do=[HOLD(), X('touched', 'mine')])}, C('mom', 'medium', look=[0, .3, 0]), [SF('stamp', 'mine', .8), POP("SAM'S BILL", 'paid', '#ffd21f', (.5, .08), .11, gain=.5)])
shot(27, 29, 'suburb', {'mom': A('scared', at=[0, .3, 3.6], do=[D('fly', 'feet', 1.4, to=[0, 3.2, 3.6], face='front'), D('look', 0, 1, yaw=0, down=.4)])}, RAW([1.2, 1.7, 11.8], [0, .9, 3.6], [.9, 1.8, 11.2], [0, 2.7, 3.6], f=50, S=7), [SF('clock', 0, .7), SF('riser', 'feet', .35)], mood='night')
shot(30, 33, 'suburb', {'mom': A('terrified', at=[0, 4.4, 4], do=[D('fly', 0, 2.1, to=[1.0, 7.0, 4], face='front'), D('panic', 0, .9), D('reach', .9, 2)]), 'sam': A('determined', at=[-2.4, 0, 6], scale=.86, do=[D('run', 0, .5, to=[-.6, 0, 5.6]), D('pull', .6, 3)])}, RAW([1.6, 2.6, 21], [-.2, 5.4, 4], [1.0, 2.4, 19.5], [.2, 6.0, 4], f=56, S=13), [SF('stretch', 'tied', .8), SF('swish', 'clothesline', .7)], ropes=[{'a': ['sam', 'hand'], 'b': ['mom', 'hip'], 'from': 'clothesline', 'sag': .5}], mood='night')
shot(34, 38, 'suburb', {'sam': A('embarrassed', at=[-5.5, .3, 3.6], scale=.86, do=[D('walk', 0, 3.1, to=[5.5, .3, 3.6])]), 'mom': A('happy', at=[-6.6, 6.6, 3.2], do=[D('slide', 0, 3.1, to=[4.6, 6.6, 3.2]), D('wave', 0, 4)])}, RAW([-3.6, 5.0, 22], [-4.6, 6.2, 3], [4.4, 5.0, 21], [4.0, 6.2, 3], f=58, S=14), [SF('boing', 'balloon', .7)], ropes=[{'a': ['sam', 'hip'], 'b': ['mom', 'hip'], 'sag': .5}])
shot(39, 40, 'suburb', {'cop': A('angry', at=[-1.6, .3, 3.4], face=14, do=[D('handsonhips', 0, 4)]), 'cop2': A('smirk', at=[1.6, .3, 3.4], face=-14, hold={'type': 'scissors', 'arm': 'L'}, do=[POSE(None, [-1.35, .1, 0])])}, RAW([1.2, 2.6, 19], [.7, 4.0, 3.4], [.9, 2.6, 17.6], f=52, S=10), [SF('siren', 0, .5), {'shake': .04, 'at': 0, 'sfx': False}])
shot(41, 41, 'suburb', {'sam': A('shock', at=[-1.2, .3, 5], face=20, scale=.86, do=[D('reach', .1, 3)]), 'mom': A('surprised', at=[1.2, 4.6, 4.4], do=[D('fly', .1, .9, to=[1.4, 5.6, 4.4], face='front')])}, RAW([.6, 4.6, 19], [0, 5.6, 4.5], [.4, 4.8, 17.5], f=50, S=11), [SF('snip', .05, 1.2), {'punch': .1, 'at': .05}], ropes=[{'a': ['mom', 'hip'], 'b': ['sam', 'hip'], 'cut': .07, 'sag': .3}])
shot(42, 43, 'suburb', {'mom': A('touched', at=[0, 8, 3.6], talk=['start', 'said'], do=[D('fly', 0, 1.7, to=[0, 9.4, 3.6], face='front'), D('reach', 'said', 2)])}, RAW([.5, 10.4, 13.8], [0, 12.2, 3.6], [.3, 11.4, 13], [0, 13.6, 3.6], f=46, S=8), [])
shot(44, 46, 'suburb', {'sam': A('cry', at=[-1.5, 0, 14], face=160, scale=.86, do=[D('look', 0, 4, yaw=0, down=-.5)]), 'mom': A('sad', at=[1.0, 10, 6], do=[D('fly', 0, 2.0, to=[1.5, 78, -34], face='front')])}, RAW([-.6, 2.3, 21.5], [.1, 7.5, 6], [-.6, 2.2, 21.5], [.3, 12, 6], f=62, S=12), [SF('whoosh_long', 0, .4)])
# ---------------------------------------------------------------- into the sky
shot(47, 49, 'bedroom', {'sam': A('determined', at=[0, 0, 5], hold=BILL(stamp='PAID', rip='ripped+0.12'), do=[HOLD(), POSE([-.62, .1, 0], [-.62, -.1, 0], at='ripped+0.12', dur=5, fade=.12)])}, C('sam', 'medium', look=[0, .3, 0]), [SF('rip', 'ripped+0.05', 1.1)], mood='night', exposure=1.5)
shot(50, 52, 'suburb', {'sam': A('scared', at=[0, .3, 4], flip=FLIP('fell-0.1', .5), do=[D('fly', 'fell', 1.3, to=[0, 17, 4], face='front'), D('dangle', 'fell', 9)])}, RAW([1.0, 3.0, 19], [0, 3.6, 4], [.6, 7.0, 21], [0, 14, 4], f=58, S=13), [SF('whoosh_long', 'fell', 1)], mood='night', exposure=1.7)
shot(53, 53, 'suburb', {'sam': A('terrified', at=[2, 6, 2], flip=180, do=[D('fly', 0, 1.2, to=[2, 21, 4], face='front'), D('dangle', 0, 9)])}, RAW([1.0, 17, 22], [1.6, 8, 0], [1.0, 25, 21], [1.8, 19, 2], f=60, S=16), [SF('whoosh', 0, .8)], mood='night', exposure=1.7)
shot(54, 54, 'opensky', {'sam': A('surprised', at=[0, 2, 0], flip=172, do=[D('dangle', 0, 9), {'eyes': 'left', 'at': .3}])}, RAW([1, 3, 18], [0, 2.4, 0], [.3, 3, 16.5], f=54, S=11), [SF('wings', 0, 1), SF('whoosh', 0, .5)], setOpts={'birds': True, 'v': 34}, mood='golden')
shot(55, 55, 'cloudtown', {'sam': A('dizzy', at=[0, -6, 6], do=[D('fly', 0, .45, to=[0, 1.4, 6], face='front'), D('fly', .45, .2, to=[0, .1, 6], face='front')])}, RAW([.6, 4.0, 19], [0, 3.6, 6], [.4, 4.0, 17.5], f=48, S=10), [SF('poof', .08, 1), SF('boing', .15, .6), {'shake': .08, 'at': .1, 'sfx': False}])
shot(56, 57, 'cloudtown', {'sam': A('surprised', at=[0, .1, 6], do=[D('look', .1, .8, yaw=.6)])}, C('sam', 'full', look=[0, .4, 0]))
shot(58, 60, 'cloudtown', {'sam': A('shock', at=[0, .1, 12], face=180, scale=.86)}, RAW([1.6, 5.0, 23], [0, 5.0, 0], [.8, 8.5, 29], [0, 5.4, -4], f=58, S=18), [SF('sparkle', 'whole', .8), POP('A WHOLE TOWN', 'whole', '#ffd21f', (.5, .08), .1, gain=.5)], extras=CR(21, 2, hover=.8, spacing=3.6))
shot(61, 61, 'cloudtown', {'chef': A('happy', at=[0, .8, 6], do=[D('float', 0, 3), D('wave', 0, 2)])}, C('chef', 'medium', look=[0, 1.0, 0]), [SF('pop', 0, .6)])
shot(62, 62, 'cloudtown', {'mailman': A('grin', at=[0, .8, 6], do=[D('float', 0, 3), D('salute', 0, 2)])}, C('mailman', 'medium', look=[0, .6, 0]), [SF('pop', 0, .6)])
shot(63, 64, 'cloudtown', None, RAW([-3, 4.8, 21], [-2, 4.4, 3], [3, 4.8, 20], [2, 4.4, 3], f=54, S=13), [], extras=CR(28, 5, hover=.8, expr='grin', do=[{'do': 'wave', 'at': 0, 'dur': 5}]))
shot(65, 65, 'cloudtown', {'mom': A('cry', at=[0, .7, 3], do=[X('happy', .4), D('run', 0, 1.1, to=[0, .3, 9], face='front')])}, RAW([.4, 4.6, 20], [0, 4.3, 5], [.2, 4.5, 18.8], f=46, S=10), [ST('heart', 'Mom', [.8, .13], .18, sfx='pop_small')], extras=CR(7, -2, hover=.8, spacing=4))
shot(66, 67, 'cloudtown', {'mom': A('touched', at=[-1.0, .1, 6], face=75, do=[D('hug', 0, 4)]), 'sam': A('happy', at=[.95, .1, 6], face=-78, scale=.86, do=[D('hug', 0, 4)])}, C([0, 4.0, 6], 'full', fov=40), [SF('stretch', .2, .4)])
OFFR = lambda ref: {'off': ref, 'side': 'R'}
shot(68, 69, 'cloudtown', {'sam': A('happy', at=[.4, .3, 6], face=-20, feet=OFFR('shoe-0.15')), 'mom': A('happy', at=[-2.0, .3, 5.6], face=60)}, RAW([1.6, 2.2, 12.8], [.1, 1.5, 6], [1.2, 2.2, 12.2], [.1, 2.0, 6], f=48, S=6), [SF('pop', 'shoe-0.15', .9)])
shot(70, 71, 'cloudtown', {'sam': A('surprised', at=[-1.3, .1, 6], face=14, scale=.86, feet=OFFR(-9), do=[D('look', 0, 3, yaw=.3, down=-.45)])}, RAW([.4, 3.6, 17.5], [-.2, 4.4, 6], [.4, 3.4, 17.5], [.1, 8.2, 5], f=56, S=11), [SF('whoosh_long', 0, .8)], props=[PR('shoe', [1.4, 1.0, 6], whirl=True, k=1.7, move={'to': [1.8, 26, 2], 'at': 0, 'dur': 1.3})])
shot(72, 72, 'cloudtown', {'sam': A('confused', at=[0, .1, 6], feet=OFFR(-9), do=[D('shrug', .1, .8)])}, C('sam', 'full', look=[0, .2, 0]), [ST('question', .1, [.78, .15], .18)])
shot(73, 74, 'cloudtown', {'sam': A('thinking', at=[0, .1, 6], feet=OFFR(-9), do=[D('look', 0, 3, yaw=0, down=.55), POSE(at=.25, dur=5, fade=.2, lR=-.75)])}, RAW([-1.8, 2.9, 12.8], [-.3, 2.2, 6], [-1.4, 2.5, 11.6], [-.4, 1.9, 6], f=48, S=6), [SF('boop', 'foot', .6)])
shot(75, 76, 'suburb', {'grandpa': A('smirk', at=[0, .5, 4], hold=BILL(rip='bill-0.1'), do=[HOLD(), POSE([-.62, .1, 0], [-.62, -.1, 0], at='bill-0.1', dur=5, fade=.12)])}, C('grandpa', 'medium', look=[0, .3, 0]), [SF('rip', 'bill-0.12', .9)], mood='golden')
shot(77, 78, 'suburb', {'grandpa': A('cool', at=[0, .5, 5], do=[D('stomp', 0, 9)]), 'boy': A('terrified', at=[-3.2, 2.5, 3.4], scale=.85, do=[D('fly', 0, 1.4, to=[-3.4, 7.2, 3.4], face='front'), D('panic', 0, 3)]), 'mailman': A('terrified', at=[3.2, 3.2, 3.2], do=[D('fly', 0, 1.4, to=[3.4, 8.4, 3.2], face='front'), D('panic', .1, 3)])}, RAW([.5, 3.2, 22], [0, 4.6, 4], [.3, 3.2, 20.5], f=54, S=13), [SF('pan', .15, .8), SF('pan', .5, .8), SF('pan', 'floated', .9)], mood='golden')
shot(79, 80, 'cloudtown', {'sam': A('surprised', at=[0, .1, 6], feet=OFFR(-9), do=[X('shock', 'gravity')])}, C('sam', 'close', look=[0, .4, 0], move='zoom-in'), [SF('riser', 0, .5)])
shot(81, 82, 'cloudtown', {'sam': A('shock', at=[0, .1, 6], do=[HOLD()], hold={'type': 'shoe', 'k': .85, 'pos': [.95, -.1, .9], 'rot': [1.1, .9, 0]}, feet=OFFR(-9))}, C('sam', 'medium', look=[0, .2, 0]), [POP('THE SHOES!', 'shoes', '#ffd21f', (.5, .08), .13, gain=.8), SF('ding', 'shoes', .8), {'punch': .1, 'at': 'shoes'}])
# ---------------------------------------------------------------- the magnet
shot(83, 85, 'cloudtown', {'sam': A('shock', at=[-1.6, .1, 13], face=170, scale=.86, feet=OFFR(-9), do=[D('look', 0, 4, yaw=0, down=-.5)])}, RAW([-.6, 3.0, 24], [0, 11, 0], [-.4, 2.6, 25.5], [0, 18, -4], f=74, S=18), [SF('boom_low', 0, .4), SF('magnet', 'giant', .7), {'shake': .05, 'at': 'magnet', 'dur': .5, 'sfx': False}], props=[MAG()])
shot(86, 88, 'cloudtown', {'mayor': A('evil', at=[0, 32, -4], do=[{'do': 'sit', 'at': 0, 'seat': 0.2}, POSE([-1.0, .3, 0], [-1.1, -.4, 0]), X('laugh', 'counting')], hold={'type': 'money', 'scale': 1.6})}, RAW([2.6, 34, 14], [0, 33, -4], [1.4, 34.6, 10], [0, 34.4, -4], f=50, S=12), [SF('cash', 'counting', .8), SF('cash', 'money', .7)], props=[MAG(quiet=True), PR('money', [-2.4, 31.2, -3.2], scale=2), PR('money', [2.6, 31.0, -3.4], scale=2, yaw=40)])
shot(89, 90, 'cloudtown', {'sam': A('determined', at=[0, .1, 7], talk=['start', 'yelled'], feet=OFFR(-9), do=[D('cheer', 0, 2, sfx=False)])}, C('sam', 'medium', look=[0, .7, 0]), [POP('SHOES OFF!', 'off', '#ff4d4d', (.5, .08), .13, gain=.7)], extras=CR(14, 0, hover=.6))
shot(91, 92, 'cloudtown', None, RAW([.8, 4.2, 25], [0, 4.6, 4], [.5, 5.2, 26], [0, 8.6, 2], f=58, S=16), [SF('whoosh_long', 'shoes', .9), SF('pop', 'shoes', .6), SF('pop', 'shoes+0.15', .6), SF('pop', 'shoes+0.3', .6)], extras=CR(28, 5, feet={'off': 'thousand+0.25', 'side': 'both'}, expr='happy', do=[{'do': 'cheer', 'at': .5, 'dur': 4}]), props=[PR('shoestorm', [0, 0, 0], start='shoes', to=[0, 32, 2], n=90, d=10, spread=.8, fly=1.1)])
shot(93, 95, 'cloudtown', {'mayor': A('shock', at=[0, 32, -4], do=[{'do': 'sit', 'at': 0, 'seat': 0.2}, D('panic', .5, 3)])}, RAW([1.6, 15, 26], [0, 23, -4], [1.0, 16, 24.5], [0, 24, -4], f=62, S=18), [*[x for i, r in enumerate(['start+0.02', 'start+0.58', 'start+1.2']) for x in (SF('clang', r, 1), {'shake': .14, 'at': r, 'dur': .3, 'sfx': False})]], props=[MAG(quiet=True), PR('shoestorm', [0, 0, 0], start=-.7, to=[0, 23.8, -4], n=110, spread=1.5, fly=.6)])
shot(96, 97, 'cloudtown', {'mayor': A('terrified', at=[0, 32, -4], do=[{'do': 'sit', 'at': 0, 'seat': 0.2}, D('panic', 0, 3), D('fly', 'cracked+0.1', .5, to=[0, 19, -4], face='front')])}, RAW([1.0, 22, 19], [0, 26.6, -4], [.7, 22, 17], [0, 26.6, -4], f=58, S=14), [SF('crack', 'cracked-0.4', 1.2), SF('shatter', 'cracked+0.05', .9), {'shake': .15, 'at': 'cracked-0.4', 'sfx': False}], props=[MAG(crack='cracked-0.4', quiet=True)])
shot(98, 99, 'opensky', {'mayor': A('terrified', at=[0, 2, 0], do=[D('panic', 0, 3)])}, C('mayor', 'close', look=[0, .5, 0]), [SF('scream', 0, .5), SF('whoosh', 0, .6)], setOpts={'v': -40})
CH = lambda n, z, **k: {'crowd': {'n': n, 'rows': max(1, n // 6), 'center': [0, 0, z], 'yaw': 0, 'spacing': 6.4, 'chute': True, 'feet': 'bare', 'expr': 'happy', 'do': [{'do': 'armsup', 'at': 0, 'dur': 9}], **k}}
shot(100, 102, 'cloudtown', {'sam': A('determined', at=[-2.6, .1, 6], feet='bare', chute='#4db8ff', scale=.9, do=[D('armsup', 0, 9), D('jump', 'jumped-0.2', .8)]), 'mom': A('happy', at=[2.9, .1, 6], feet='bare', chute='#ff6f91', do=[D('armsup', 0, 9), D('jump', 'jumped-0.1', .8)])}, RAW([.8, 4.6, 27], [0, 5.4, 5], [.5, 4.2, 25.5], [0, 6.0, 5], f=56, S=16), [SF('swish', 'bedsheets', .8), SF('swish_soft', 'jumped', .8)], extras=CH(6, -1))
shot(103, 105, 'opensky', {'sam': A('laugh', at=[-3.0, 1, 2], feet='bare', chute='#4db8ff', scale=.9, do=[D('armsup', 0, 9), D('fly', 0, 2.6, to=[-2.6, -1, 2], face='front')]), 'mom': A('happy', at=[3.2, 2.5, 1], feet='bare', chute='#ff6f91', do=[D('armsup', 0, 9), D('fly', 0, 2.6, to=[2.8, .4, 1], face='front')])}, RAW([1.5, 5, 30], [0, 4.4, 0], [-.8, 4, 28], [0, 3.6, 0], f=56, S=17), [SF('sparkle', 'dandelions', .8), SF('whoosh_long', 0, .4)], extras=CH(18, -9, lift={'y': 2, 'spread': 24, 'v': -1.2}, spacing=8.5), setOpts={'v': -9}, mood='golden')
# ---------------------------------------------------------------- home
shot(106, 107, 'suburb', {'grandpa': A('smirk', at=[0, .5, 4], do=[D('armscross', 0, 4)])}, RAW([.8, 3.0, 19], [0, 5.0, 3], [.5, 3.2, 17.5], [0, 4.8, 3], f=54, S=11), [SF('pan', .15, .5)], extras=CH(12, -4, lift={'y': 13, 'spread': 12, 'v': -4}))
shot(108, 110, 'suburb', {'sam': A('laugh', at=[-2.0, 0, 6], face=25, scale=.86, feet='bare'), 'grandpa': A('smirk', at=[1.7, .5, 5], face=-20, talk=True, do=[D('nod', 0, .8), D('stomp', 'Frying', 2)])}, RAW([.6, 4.0, 20], [0, 3.2, 5], [.2, 3.9, 18.5], f=50, S=10), [SF('pan', 'Frying', .9), SF('pan', 'pans', .9), SF('laughs', 'pans', .35)])
shot(111, 112, 'plaza', {'chef': A('laugh', at=[-2.6, 0, 7.6], face=20, do=[D('cheer', 'free', 1.5, sfx=False)]), 'mailman': A('happy', at=[2.7, 0, 7.6], face=-20, do=[D('clap', 0, 3)])}, RAW([.8, 4.4, 23], [0, 4.0, 7], [.4, 4.4, 21], f=52, S=12), [POP('FREE!', 'free', '#7dff6a', (.5, .08), .16, gain=.8), SF('ding', 'free', .7)], feet='bare', props=[PR('gravmeter', [0, 0, 8], cross=True)], extras=CR(7, -1, spacing=3.4, expr='grin'))
shot(113, 114, 'park', None, RAW([-3.5, 2.6, 21], [-3, .7, 7], [2.5, 2.4, 19], [2.5, .4, 7], f=42, S=8), [SF('boop', 'barefoot', .5)], feet='bare', extras=CR(12, 7, rows=2, spacing=2.6, do=[{'do': 'stomp', 'at': 0, 'dur': 9}]))
shot(115, 115, 'plaza', {'mayor': A('proud', at=[0, 0, 8], do=[D('handsonhips', 0, 3)])}, C('mayor', 'medium', look=[0, .6, 0], move='zoom-in'), [SF('boing', .2, .4)])
shot(116, 118, 'plaza', {'mayor': A('love', at=[0, 0, 8], do=[POSE(lL=0, at=0, dur=.1), D('stomp', 'loves', .1), POSE(at='loves', dur=5, fade=.25, lR=-.6)])}, RAW([1.8, 2.9, 17], [0, 1.0, 8], [1.2, 2.2, 14.6], [0, -.2, 8], f=46, S=6), [{'glint': [.4, 1, 9.2], 'at': 'golden'}, SF('sparkle', 'golden', .9)])
shot(119, 122, 'suburb', {'sam': A('surprised', at=[-2.2, 0, 13], face=165, scale=.86, feet='bare', do=[D('look', 0, 4, yaw=0, down=-.45), D('point', 'tiny', 3, dir='up')]), 'mom': A('surprised', at=[2.0, 0, 13], face=190, feet='bare', do=[D('look', 0, 4, yaw=0, down=-.45)]), 'mayor': A('terrified', at=[.3, 40, -14], flip=180, do=[D('fly', 0, 2.8, to=[.4, 62, -36], face='front'), D('dangle', 0, 9)])}, RAW([0, 2.6, 24.5], [0, 7.5, 6], [0, 2.4, 25], [0, 14.5, 4], f=60, S=14), [SF('whoosh_long', 'dot', .4)])
shot(123, 123, 'suburb', {'sam': A('grin', at=[-2.3, 0, 5.4], scale=.86, feet='bare', do=[D('wave', 0, 2)]), 'mom': A('happy', at=[.1, 0, 5], feet='bare'), 'grandpa': A('smirk', at=[2.8, .2, 5], do=[D('wave', .05, 2, arm='L')])}, RAW([.4, 4.4, 24], [.2, 4.1, 5], [.2, 4.4, 22.8], f=50, S=12))
shot(124, 125, 'opensky', {'mayor': A('terrified', at=[0, 1, 0], flip=176, do=[D('dangle', 0, 9)])}, RAW([.8, 2.4, 19], [.6, 1.4, 0], [1.4, 3.2, 27], [.6, 2.8, 0], f=52, S=12), [SF('whoosh_long', 0, .6), SF('buzzer', 'bill', .5)], setOpts={'v': 16}, props=[PR('bill', [3.1, 4.4, 1], scale=1.35, yaw=-12)], out='fade')
story = {
  'title': 'In This Town, Gravity Costs Money', 'fps': 30, 'width': 720, 'height': 1280, 'tail': 1.5,
  'style': {'caption': {'preset': 'bold'}, 'townshoes': {'color': '#7a35e8', 'sole': '#f5c22b'}},
  'cast': {
    'sam': {'preset': 'hero'}, 'mom': {'preset': 'mom', 'skin': '#eab98e', 'extras': ['bigfreckles', 'lashes']},
    'grandpa': {'preset': 'grandpa', 'feet': 'pan', 'skin': '#d9a47c'}, 'chef': {'preset': 'chef', 'skin': '#8a5a36'},
    'mom2': {'skin': '#a5714a', 'top': 'sweater', 'shirt': '#ff7a3a', 'pants': '#33384a', 'hair': 'curly', 'hairColor': '#2a1810', 'extras': ['lashes']},
    'mailman': {'skin': '#e9b98f', 'top': 'shirt', 'shirt': '#5a9be0', 'pants': '#24407a', 'hat': 'cap', 'hatColor': '#24407a', 'satchel': True, 'hair': 'short', 'hairColor': '#b8412a', 'extras': ['freckles']},
    'boy': {'preset': 'boy', 'skin': '#c58c5c'}, 'teacher': {'top': 'sweater', 'shirt': '#e8457a', 'pants': '#33384a', 'hair': 'bun', 'hairColor': '#5a3a1e', 'skin': '#c58c5c', 'extras': ['glasses', 'lashes']},
    'rich': {'skin': '#e9b98f', 'top': 'suit', 'shirt': '#22252e', 'accent': '#f5c22b', 'pants': '#22252e', 'hat': 'top', 'hatColor': '#22252e', 'hair': 'short', 'hairColor': '#777777', 'extras': ['stache']},
    'rich2': {'skin': '#8a5a36', 'top': 'suit', 'shirt': '#b3132e', 'accent': '#f5c22b', 'pants': '#5a0a18', 'hair': 'bun', 'hairColor': '#1b120c', 'extras': ['shades', 'lashes']},
    'cop': {'preset': 'cop', 'shirt': '#3b2a78', 'pants': '#221a48', 'hatColor': '#221a48', 'shirtDesign': 'guard:GRAVITY', 'accent': '#f5c22b', 'extras': ['stache'], 'skin': '#c58c5c'}, 'cop2': {'preset': 'cop', 'shirt': '#3b2a78', 'pants': '#221a48', 'hatColor': '#221a48', 'shirtDesign': 'guard:GRAVITY', 'accent': '#f5c22b', 'extras': ['shades'], 'skin': '#e9b98f'},
    'mayor': {'preset': 'mayor', 'shoes': '#ffc21a', 'sole': '#ffe27a', 'ownshoes': True, 'skin': '#e9b98f'}},
  'music': [{'at': 'c0', 'mood': 'funny'}, {'at': 'c21', 'mood': 'calm'}, {'at': 'c27', 'mood': 'mystery'}, {'at': 'c34', 'mood': 'funny'}, {'at': 'c39', 'mood': 'tension'}, {'at': 'c41', 'mood': 'sad'}, {'at': 'c50', 'mood': 'chase'}, {'at': 'c55', 'mood': 'wonder'}, {'at': 'c73', 'mood': 'mystery'}, {'at': 'c83', 'mood': 'spooky'}, {'at': 'c89', 'mood': 'epic'}, {'at': 'c100', 'mood': 'wonder'}, {'at': 'c106', 'mood': 'happy'}, {'at': 'c115', 'mood': 'funny'}],
  'shots': shots}
json.dump(story, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'story.json'), 'w'), indent=1)
print(len(shots), 'shots')
