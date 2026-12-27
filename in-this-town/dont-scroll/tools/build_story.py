"""Writes story.json for "Don't Scroll"."""
import json, os
shots = []
def shot(a, b, set_, cast=None, cam=None, fx=None, **k):
    s = {'c': [a, b], 'set': set_}
    if set_ == 'park': s['setOpts'] = {'nofountain': True}
    if set_ == 'plaza': s['setOpts'] = {'open': True, 'nofountain': True}
    if set_ == 'classroom': s['setOpts'] = {'nodesks': True, 'board': '7 x 8 = ?'}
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
def SF(n, at=0, gain=1): return {'sfx': n, 'at': at, 'gain': gain}
def PR(t, at, **k): return {'type': t, 'at': at, **k}
POSE = lambda aR=None, aL=None, at=0, dur=20, fade=.01, **k: D('pose', at, dur, fade=fade, pose={**({'aR': aR} if aR else {}), **({'aL': aL} if aL else {}), **k})
ROW = lambda n, z=0, yaw=0, **k: {'walkers': 0, 'crowd': {'n': n, 'rows': max(1, round(n / 7)), 'center': [0, 0, z], 'yaw': yaw, 'spacing': 2.8, **k}}
SH = lambda a, at, d=.4: {'shake': a, 'at': at, 'dur': d, 'sfx': False}
PUFF = lambda at, at0, **k: PR('pepper', at, at0=at0, **{'n': 1, 'clouds': 16, 'cloud': '#ffffff', 'reach': 2.4, 'wide': 2.6, 'dur': .5, 'life': .7, 'cs': 1.8, 'dir': [0, .5, .3], **k})

SAM = {'preset': 'hero'}
MIA = {'preset': 'sister'}
MAYOR = {'preset': 'mayor', 'skin': '#f1c9a5', 'hair': 'bald', 'hat': 'top', 'hatColor': '#141418', 'oldman': True, 'extras': [], 'shirt': '#6a2fb0', 'accent': '#ffd21f', 'chain': True}
TEACH = {'top': 'sweater', 'shirt': '#e8457a', 'pants': '#33384a', 'hair': 'bun', 'hairColor': '#5a3a1e', 'skin': '#c58c5c', 'extras': ['glasses', 'lashes']}
GRAN = {'preset': 'grandpa', 'hat': None, 'oldman': True, 'extras': ['glasses']}
YOU = {'skin': '#e9b98f', 'top': 'sweater', 'shirt': '#2f5fe0', 'accent': '#ffd94a', 'shirtDesign': 'star', 'hair': 'messy', 'hairColor': '#3b2716', 'hat': 'beanie', 'hatColor': '#2f5fe0', 'extras': []}
MANC = {'skin': '#e9b98f', 'top': 'stripes', 'shirt': '#ff7a1e', 'hair': 'short', 'hairColor': '#3b2716', 'pants': '#2b3a55'}
SW = [SF('whoosh', 0, 0)]
SWIPE = lambda at, g=1: [SF('whoosh', at, 1.0 * g), SF('whoosh_long', at, .7 * g)]
TAP = lambda at, g=1: [SF('impact', at, .8 * g), SF('boom_low', at, .7 * g), SH(.14, at, .35)]
TH = lambda at, **k: PR('thumb', at, **k)
WIN = {'captions': True}
# --------------------------------------------------------------- hook: the thumb already presses on a house, everybody stares at you
HC = {'sam': lambda e, do=None: A(e, at=[-1.75, 0, 6.2], face=2, do=do), 'mia': lambda e, do=None: A(e, at=[1.55, 0, 6.4], face=-2, scale=.78, do=do)}
HCAM = RAW([0, 3.5, 19.6], [0, 7.6, 0], [0, 3.6, 18.4], [0, 7.4, 0], f=60, S=14)
shot(0, 1, 'park', {'sam': HC['sam']('shock', [X('scared', 'can')]), 'mia': HC['mia']('shock', [X('worried', 'can')])}, HCAM,
     [SF('impact', 0, .9), SF('boom_low', 0, .8), SH(.12, 0, .3), *SWIPE(.42), SF('wood_break', .42, .5)], dof=0,
     props=[PR('house', [0, 0, -5], swipe=.42), TH([.6, 9.6, -2.6], size=3.1, swipe=.42, lean=-16)], crowd={'n': 10, 'rows': 2, 'center': [0, 0, 2.6], 'yaw': 0, 'spacing': 2.5, 'expr': 'shock'})
shot(2, 2, 'park', {'sam': HC['sam']('scared'), 'mia': HC['mia']('worried')}, RAW([-1.7, 4.6, 13.0], [-1.7, 4.2, 6], [-1.7, 4.6, 11.2], f=40, S=4), [SF('whoosh', 0, .25), SF('gasp_hit', .02, .2)], crowd={'n': 10, 'rows': 2, 'center': [0, 0, 2.6], 'yaw': 0, 'spacing': 2.5, 'expr': 'shock'})
shot(3, 4, 'park', {'man': A('scared', at=[0, 0, 4], face=0, do=[D('look', 0, 3, down=-.5), X('terrified', 'scroll')]), 'mia': A('scared', at=[-2.9, 0, 2.2], face=20, scale=.78), 'k2': A('scared', at=[2.9, 0, 2.2], face=-20)},
     RAW([1.4, 3.0, 15.6], [0, 5.6, 3], [1.0, 3.0, 14.4], [0, 5.5, 3], f=58, S=10), [SF('riser', 0, .4), *TAP('scroll+.12')], props=[TH([.2, 5.6, 4.4], size=1.75, tap='scroll+.12', hover=7.5, lean=-12)])
shot(5, 6, 'park', {'man': A('terrified', at=[0, 0, 4], face=0, swipe='disappears', do=[D('panic', 0, 3)]), 'mia': A('scared', at=[-2.9, 0, 2.2], face=20, scale=.78, do=[X('shock', 'disappears+.1')]), 'k2': A('scared', at=[2.9, 0, 2.2], face=-20, do=[X('shock', 'disappears+.1')])},
     RAW([-.8, 3.0, 15.0], [0, 5.0, 3], [-.6, 3.0, 13.8], f=56, S=10), [*SWIPE('disappears'), SF('pop', 'disappears+.12', .7)], props=[TH([.2, 5.6, 4.4], size=1.75, swipe='disappears', lean=-12)])
shot(7, 9, 'school', {'k1': A('shock', at=[-4.2, 0, 7], face=180, do=[D('armsup', 'took', 3)]), 'k3': A('shock', at=[3.6, 0, 7.6], face=180, scale=.8, do=[D('jump', 'took+.1', .5)])},
     RAW([1.5, 5.4, 25], [0, 11, -10], [1.0, 5.4, 23.4], f=66, S=20), [*TAP('thumb', .6), *SWIPE('took+.15', .8), SF('roof_break', 'took+.1', .7), SF('rubble_fall', 'our', .6)],
     building={'swipe': 'took+.15'}, props=[TH([1, 17.6, -8], size=5.2, tap='thumb', swipe='took+.15', hover=22, lean=-15), PR('rubble', [0, .3, -12], at0='took+.15', r=9, v=1.6, n=70, floor=0, size=1.5, ring=False)])
shot(10, 12, 'classroom', {'teacher': A('happy', at=[0, 0, 4.4], face=180, do=[D('talk', 0, 2), D('point', 0, 1.0, dir='side')], swipe='took+.12'), 'k1': A('surprised', at=[-2.0, 0, .2], face=0, scale=.62), 'k3': A('surprised', at=[2.0, 0, .2], face=0, scale=.62)},
     RAW([.5, 4.0, -5.6], [0, 4.3, 5], [.4, 4.0, -4.8], f=60, S=9), [{'say': '7 x 8 is...', 'on': 'teacher', 'at': .1, 'dur': 1.1, 'sfx': False}, *TAP('it', .4), *SWIPE('took+.12', .6)], props=[PR('thumb', [0, 5.2, 4.0], yaw=180, size=1.5, tap='it', swipe='took+.12', hover=9, lean=12)])
shot(13, 14, 'opensky', {'teacher': A('talk', at=[0, 2.2, 0], face=0, do=[D('talk', 0, 3), D('point', 0, 3, dir='side')])}, RAW([1.2, 4.6, 9.6], [0, 5.6, 0], [.8, 4.7, 8.6], f=56, S=8), [{'say': '...56! Any questions?', 'on': 'teacher', 'at': .12, 'dur': 1.2, 'sfx': False}, SF('whoosh_long', 0, .6)],
     props=[TH([0, 7.35, -.2], size=1.6, lean=-10, ring=False)])
# --------------------------------------------------------------- anything to keep you here
shot(15, 17, 'plaza', {'sam': A('nervous', at=[-1.8, 0, 7], face=0, do=[D('wave', 0, 3)]), 'mia': A('grin', at=[1.5, 0, 7.4], face=0, scale=.78, do=[POSE([-3.0, 0, -.12], [-3.0, 0, .12])])}, RAW([0, 3.6, 21.5], [0, 4.6, 4], [0, 3.6, 19.8], f=52, S=12), [SF('crowd_gasp', 0, .3), SF('cheer', .5, .35)],
     crowd={'n': 14, 'rows': 2, 'center': [0, 0, 3.4], 'yaw': 0, 'spacing': 2.6, 'expr': 'grin', 'do': [D('wave', 0, 4)]}, props=[PR('sign', [.5, 3.0, 6.9], text='PLEASE STAY!', scale=1.5)])
shot(18, 19, 'plaza', {'c1': A('grin', at=[-2.7, 0, 4], do=[D('dance', 0, 3)]), 'c2': A('laugh', at=[0, 0, 6.4], do=[D('dance', 0, 3)]), 'c3': A('grin', at=[2.7, 0, 4], do=[D('dance', 0, 3)])}, RAW([-.8, 2.0, 19.6], [0, 4.0, 5], [.6, 2.0, 18.6], f=50, S=10), [SF('whistle', .05, .5), SF('clap_1', .3, .5), SF('clap_2', .65, .5)])
shot(20, 22, 'plaza', {'gran': A('strain', at=[0, 0, 5], do=[D('armsup', 0, 4)], expr2=None), 'k2': A('laugh', at=[-3.6, 0, 2.4], face=30, do=[D('clap', 0, 3)])}, RAW([1.0, 3.4, 17.6], [0, 5.2, 5], [.6, 3.4, 16.4], f=54, S=10), [SF('hen1', 0, .7), SF('hen3', 'juggles', .8), SF('hen2', 'chickens', .9), SF('whoosh', 'juggles', .3)],
     props=[PR('juggle', [0, 5.6, 5.6], n=4, h=3.6, w=1.9, hs=.62, rate=1.1)])
shot(23, 25, 'plaza', {'mayor': A('proud', at=[0, 0, 5], do=[X('surprised', 'his'), X('shock', 'on'), D('salute', 0, .8), D('panic', 'on', 2)])}, RAW([-.9, 4.0, 16.0], [0, 4.7, 5], [-.6, 4.4, 14.2], [0, 4.9, 5], f=48, S=8), [SF('fuse_burn', 'his', .5), SF('fire_crackle', 'hat', 1.2), SF('whoosh', 'hat', .5)],
     props=[PR('flame', [0, 6.7, 5], lit='hat', scale=.95)])
# --------------------------------------------------------------- Sam, Mia and you
shot(26, 26, 'suburb', {'sam': A('smile', spot='sidewalk', do=[D('wave', 0, .8)])}, C('sam', 'medium', side=6), [SF('pop', 0, .5)])
shot(27, 29, 'suburb', {'sam': A('sus', spot='sidewalk', do=[X('smirk', 'see'), D('point', 'see', 1.5)])}, C('sam', 'close', 'push', side=-4, amount=.5), [SF('boop', 'see', .5)])
shot(30, 30, 'suburb', {'sam': A('laugh', spot='sidewalk', do=[X('laugh', 0)])}, C('sam', 'extreme', 'pull', side=6), [SF('giggle', .3, .5)])
shot(31, 33, 'suburb', {'mia': A('happy', at=[0, 0, 3.6], scale=.78, do=[D('cheer', 'sister', 1)]), 'sam': A('smile', at=[-2.2, 0, 2.4], face=25)}, RAW([.6, 3.0, 13.6], [-.5, 3.4, 3.6], [.2, 3.0, 12.4], f=48, S=8), [SF('pop', 'mia', .6)])
shot(34, 36, 'suburb', {'mia': A('grin', at=[0, 0, 3.6], scale=.78, do=[D('wave', 0, 3)])}, RAW([.5, 3.0, 11.8], [0, 3.3, 3.6], [.3, 3.0, 11.0], f=46, S=7), [{'flicker': ['day', 'sunset', 'night'], 'at': 0, 'every': .44, 'sfx': 'swish_soft'}])
shot(37, 38, 'suburb', {'mia': A('sad', at=[0, 0, 3.6], scale=.78, do=[D('wave', 0, .6), D('look', .8, 2, down=.4)])}, RAW([.4, 2.9, 10.4], [0, 3.2, 3.6], [.4, 2.9, 9.0], f=44, S=6), mood='night')
# --------------------------------------------------------------- the white line
LN = lambda x, z, **k: PR('worldline', [x, 0, z], L=300, total=73.95, **k)
shot(39, 42, 'farm', {'sam': A('surprised', at=[13.6, 0, 9.0], face=165), 'mia': A('surprised', at=[16.2, 0, 9.4], face=165, scale=.78)}, RAW([19, 8.0, 25], [16, 3.0, 3], [18, 7.4, 23], f=54, S=16), [SF('sparkle', 'white', .5)], props=[LN(59, 2.0)])
shot(43, 44, 'farm', None, RAW([16.5, 3.4, 15.5], [14.5, 2.4, 2], [21.5, 3.2, 14.5], [19.5, 2.2, 2], f=48, S=9), [SF('sand_pour', 0, .5), SF('tick', 'every', .8), SF('tick', 'every+.4', .8)], props=[LN(56, 2.0)])
shot(45, 46, 'farm', {'sam': A('confused', at=[14.5, 0, 7], do=[D('shrug', 'knows', 1.2)]), 'mia': A('thinking', at=[17.4, 0, 7.2], scale=.78)}, RAW([16.4, 3.8, 21], [16, 3.8, 6], [16.3, 3.8, 19.6], f=48, S=9), [{'icon': 'question', 'on': 'sam', 'at': 'why'}], props=[LN(50, 2.4)])
# --------------------------------------------------------------- the thumb takes Mia
shot(47, 49, 'suburb', {'sam': A('smile', at=[-1.7, 0, 3.8], face=6, do=[X('worried', 'went'), D('look', 'went', 2, down=-.5)]), 'mia': A('smile', at=[1.6, 0, 4.0], face=-6, scale=.78, do=[X('scared', 'went'), D('look', 'went', 2, down=-.5)])}, RAW([0, 1.8, 17.0], [0, 5.4, 2], [0, 1.8, 15.8], [0, 6.0, 2], f=54, S=10), [{'mood': 'storm', 'at': 'went', 'sfx': False}, SF('night_hit', 'went', .35), SF('boom_low', 'dark+.25', .4)])
shot(50, 51, 'suburb', {'sam': A('terrified', at=[-2.7, 0, 3.4], face=20), 'mia': A('terrified', at=[1.0, 0, 4.0], scale=.78)}, RAW([-1.0, 1.2, 19], [.2, 7.4, 3], [-.6, 1.2, 17.8], [.2, 7.0, 3], f=60, S=16), [SF('riser', 0, .5), SF('whoosh_long', 0, .7)], mood='storm', exposure=1.9, props=[TH([.3, 6.4, 3.8], size=2.7, wait=0, tap=60, hover=3.5, lean=-14)])
shot(52, 52, 'suburb', {'mia': A('terrified', at=[1.0, 0, 4.0], scale=.78, do=[D('tremble', 0, 2), D('look', 0, 2, down=-.5)])}, RAW([1.8, 1.6, 13.4], [1.0, 5.0, 3.8], [1.6, 1.6, 12.4], f=58, S=8), None, mood='storm', exposure=1.9, props=[TH([1.1, 5.6, 4.0], size=1.9, tap=60, hover=2.0, lean=-10)])
shot(53, 54, 'suburb', {'sam': A('determined', at=[-5.4, 0, 4.2], do=[{'do': 'run', 'at': 0, 'to': [-1.4, 0, 4.2], 'dur': .42}, {'do': 'turn', 'to': 25, 'at': .36, 'dur': .1}, POSE(aL=[-.2, 0, .85], at=.38, fade=.1)]), 'mia': A('terrified', at=[1.6, 0, 4.2], face=-20, scale=.78, do=[POSE(aR=[-.2, 0, -.95], at=.3, fade=.1)])}, RAW([.2, 3.2, 17.0], [0, 3.6, 4], [.1, 3.2, 15.4], f=46, S=8), [SF('clap_2', 'grabbed', .5)], mood='storm', exposure=1.9)
shot(55, 57, 'suburb', {'sam': A('scared', at=[-1.5, 0, 5.0], face=4, do=[X('terrified', '#2'), POSE(aL=[-.1, 0, .85])]), 'mia': A('scared', at=[1.75, 0, 4.7], face=-4, scale=.8, swipe='scroll+.42', do=[X('terrified', '#2'), POSE(aR=[-.1, 0, -.95])])}, RAW([.1, 3.6, 17.0], [.1, 4.6, 4.8], [.1, 3.6, 14.6], [.1, 4.6, 4.8], f=48, S=7),
     [*TAP('scroll+.1', .4), *SWIPE('scroll+.42')], mood='storm', exposure=1.9, props=[TH([1.8, 4.3, 5.0], size=1.55, tap='scroll+.1', swipe='scroll+.42', hover=3.6, lean=-14)])
shot(58, 60, 'suburb', {'sam': A('shock', at=[0, 0, 4.4], face=14, do=[X('sad', 'holding'), X('cry', 'nothing+.2'), POSE(aL=[-1.3, 0, .15]), D('look', .5, 3, down=.35)])}, RAW([1.2, 3.8, 10.4], [.3, 3.8, 4.4], [2.2, 5.6, 15.5], [.3, 3.2, 4.4], f=48, S=8), [SF('sob', 'nothing', .5)], mood='storm', exposure=1.9)
# --------------------------------------------------------------- the tower
crew = {'n': 10, 'rows': 1, 'center': [0, 0, -1.5], 'yaw': 0, 'spacing': 2.8, 'expr': 'determined', 'do': [D('cheer', 0, 9)]}
shot(61, 62, 'plaza', {'sam': A('determined', at=[-3.0, 0, 8.4], face=70, do=[D('point', 0, 2, dir='up')])}, RAW([1.0, 2.8, 23], [0, 5.0, 3], [.6, 3.0, 21.4], f=50, S=12), [SF('impact', 'car', .8), SF('car_door', 'car+.02', .6), SF('tyre_stop', 'stacked', .3), SH(.12, 'car')], crowd=crew, props=[PR('tower', [.6, 0, 4], n=2, kinds=['car', 'car'], grow=[[1, 'car']])])
shot(63, 63, 'plaza', {'sam': A('strain', at=[-3.0, 0, 8.4], face=70, do=[D('point', 0, 2, dir='up')])}, RAW([-1.0, 2.4, 23], [0, 6.0, 3], [-.6, 2.4, 21.6], f=50, S=12), [SF('thud', 'couch', 1), SH(.1, 'couch')], crowd=crew, props=[PR('tower', [.6, 0, 4], n=3, kinds=['car', 'car', 'couch'], grow=[[2, 'couch']])])
shot(64, 65, 'plaza', None, RAW([1.4, 8.6, 20.5], [-.1, 8.8, 4], [.6, 8.8, 18.6], [-.2, 9.2, 4], f=46, S=9), [SF('thud', 'every', .9), SF('cow_moo', 'cow+.06', 1.7), SH(.1, 'every')], props=[PR('tower', [.6, 0, 4], n=4, kinds=['car', 'car', 'couch', 'cow'], grow=[[3, 'every']]), ])
shot(66, 68, 'plaza', {'sam': A('determined', at=[.6, 76.9, 4], do=[D('point', 0, 3, dir='up')])}, RAW([4, 5, 24], [0, 10, 4], [3, 80, 19], [.6, 77.5, 4], f=58, S=20, ease='inout'), [SF('whoosh_long', 0, .9), SF('riser', 0, .4), *[SF('thud', .05 + i * .15, .45) for i in range(7)]], props=[PR('tower', [.6, 0, 4], n=27, rain=[0, .045, 4]), PR('cloudring', [.6, 62, 4], r=9, s=3.0, n=34)])
# --------------------------------------------------------------- the glass sky and you
TOP = lambda **k: PR('couch', [0, -2.1, .2], color='#e8453c', **k)
shot(69, 70, 'skytop', {'sam': A('surprised', at=[0, 0, 0], face=150, do=[POSE(aR=[-2.7, 0, -.1], at='sky', fade=.25)])}, RAW([3.4, 2.4, 8.6], [0, 5.0, -.8], [2.8, 2.4, 7.8], f=56, S=8), [SF('ice_crack', 'cold', .35), SF('glass_clink', 'sky+.25', .4)], props=[TOP(), PR('frost', [1.5, 6.9, -2.0], at0='sky+.25', size=2.6)])
shot(71, 71, 'skytop', {'sam': A('shock', at=[0, 0, -.9], face=180, do=[POSE(aR=[-2.35, 0, -.35], aL=[-2.35, 0, .35])])}, RAW([.5, 4.2, -11.0], [0, 4.5, 0], [.3, 4.2, -9.6], f=48, S=7), [SF('glass_knock1', 'glass', 1.3)], props=[TOP(), PR('frost', [-1.6, 5.5, -2.25], at0=0, size=2.4), PR('frost', [1.6, 5.5, -2.25], at0=0, size=2.4, seed=4)])
Y0 = {'at': [0, -49, -44], 'scale': 14}
shot(72, 74, 'skytop', {'you': A('calm', **Y0), 'sam': A('shock', at=[-2.1, 0, 0], face=180, do=[D('gasp', 'giant', 1)])}, RAW([.6, 9.0, 10], [-1.2, 1.2, -1], [.5, 2.0, 13.5], [0, 7.4, -4], f=60, S=12, ease='inout'), [SF('night_hit', 'giant', .8), SF('riser', 0, .4)], setOpts={'room': True}, props=[PR('couch', [-2.1, -2.1, .2], color='#e8453c')], dof=0)
shot(75, 75, 'skytop', {'you': A('calm', **Y0, do=[X('surprised', .12)])}, RAW([0, 10, 22], [0, 13.5, -40], [0, 11, 4], [0, 13.5, -40], f=50, S=30, ease='out'), [SF('impact', 'yours', .25), SF('boom_low', 'yours', .22)], setOpts={'room': True}, dof=0)
shot(76, 77, 'skytop', {'you': A('surprised', **Y0), 'sam': A('furious', at=[0, 0, 0], face=200, do=[D('type', 'knocked-.1', .5), POSE(aR=[-2.4, 0, -.2], aL=[-2.4, 0, .2], at='back-.05', fade=.08), {'do': 'turn', 'to': 170, 'at': 'give', 'dur': .1}])}, RAW([-2.6, 2.0, 11.5], [.6, 6.0, -4], [-2.2, 2.0, 10.4], f=60, S=8), [SF('glass_knock1', 'knocked', 1.8), SF('glass_knock2', 'knocked+.17', 1.8), SF('glass_knock1', 'knocked+.34', 1.8), SF('glass_knock2', 'back', 2), SH(.12, 'back')], setOpts={'room': True}, props=[TOP()], dof=0)
shot(78, 79, 'skytop', {'you': A('calm', **Y0, do=[X('asleep', 'blinked-.02'), X('calm', 'blinked+.16')], blink=False)}, RAW([0, 11, 6], [0, 13.5, -40], [0, 11, 0], f=50, S=30), [SF('pop_small', 'blinked', .8), SF('pop_small', 'blinked+.17', .6)], setOpts={'room': True}, dof=0)
# --------------------------------------------------------------- the line is the video
shot(80, 81, 'skytop', {'sam': A('sad', at=[0, 0, 0], face=0, do=[D('look', 'looked', 3, down=.3), X('surprised', 'down')])}, RAW([.8, 7.6, 7.8], [0, 4.0, 0], [.6, 7.9, 7.0], f=50, S=7), None, props=[TOP()])
shot(82, 84, 'suburb', None, RAW([10, 74, 112], [0, 0, 42], [6, 60, 104], [0, 0, 44], f=50, S=60), [SF('sparkle', 'line', .8), SF('whoosh_long', 0, .5)], props=[PR('worldline', [-8, .1, 54], L=70, total=73.95, w=4)], dof=0)
shot(85, 86, 'suburb', None, RAW([8, 20, 92], [0, 3, 46], [5, 17, 86], [0, 3, 46], f=50, S=40), [SF('boop', 'road', .4)], props=[PR('worldline', [-8, .1, 54], L=70, total=73.95, w=4)], dof=0)
shot(87, 88, 'suburb', {'sam': A('shock', at=[-1.6, 0, 6], do=[D('armsup', 0, 2)]), 'k2': A('shock', at=[1.8, 0, 5.6])}, RAW([0, 4.0, 19], [0, 5.4, 2], [0, 4.0, 18.4], f=56, S=14), [{'phone': True, 'at': 'this-.1', 'dur': .55}, SF('whoosh_long', 'this-.1', .9), SF('ding', 'video', .6)], hotbar='this', dof=0,
     crowd={'n': 12, 'rows': 2, 'center': [0, 0, 1.6], 'yaw': 0, 'spacing': 2.6, 'expr': 'shock'})
shot(89, 90, 'suburb', {'sam': A('terrified', at=[-1.6, 0, 6], do=[D('panic', 0, 3)]), 'k2': A('terrified', at=[1.8, 0, 5.6], do=[D('panic', 0, 3)])}, RAW([0, 4.0, 18.4], [0, 5.4, 2], [0, 4.0, 17], f=56, S=14), [{'phone': True, 'at': -2}, {'icon': 'clock', 'pos': [.5, .12], 'at': 'almost', 'dur': 1}, *[SF('tick', .1 + i * .28, 1) for i in range(5)]], hotbar=-1, dof=0,
     crowd={'n': 12, 'rows': 2, 'center': [0, 0, 1.6], 'yaw': 0, 'spacing': 2.6, 'expr': 'terrified', 'do': [D('panic', 0, 3)]})
shot(91, 92, 'farm', {'sam': A('surprised', at=[14.2, 0, 7.6], face=150)}, RAW([15, 5.0, 22], [17, 3.0, 2], [16, 4.8, 20.4], f=50, S=12), [SF('ding', 'ends', .8), SF('sparkle', 'ends', .6)], hotbar=0, props=[PR('worldline', [-42, 0, 2], L=120, total=59.45), PR('sign', [19.0, .6, 1.2], text='THE END', scale=1.9)])
shot(93, 94, 'plaza', {'sam': A('surprised', at=[0, 0, 6.4], do=[D('spin', 'again', .5), X('happy', 'again')])}, RAW([0, 3.4, 18.4], [0, 4.6, 4], [0, 3.4, 17.0], f=50, S=10), [SF('whoosh', 'starts', .7), SF('day_chime', 'again', .6)], **{'in': 'glitch'}, crowd={'n': 12, 'rows': 2, 'center': [0, 0, 2.4], 'yaw': 0, 'spacing': 2.6, 'expr': 'surprised', 'do': [D('cheer', 'again', 3, expr='happy')]})
# --------------------------------------------------------------- everybody comes back
shot(95, 96, 'school', {'k1': A('happy', at=[-3.4, 0, 7], face=180, do=[D('cheer', 'back', 2)]), 'k3': A('happy', at=[3.4, 0, 7.4], face=180, scale=.8, do=[D('jump', 'back', .5)])}, RAW([-1.5, 4.6, 25], [0, 9, -10], [-1.0, 4.6, 23.6], f=64, S=20), [SF('whoosh_long', 'comes', .7), SF('impact', 'back', .4), SF('rubble_fall', 'back', .25), SH(.2, 'back', .45)], building={'drop': 'back'})
shot(97, 98, 'classroom', {'teacher': A('talk', at=[0, 0, 4.4], face=180, drop='comes', do=[D('talk', 0, 3), D('point', 'comes+.1', 3, dir='side')]), 'k1': A('happy', at=[-2.0, 0, .2], face=0, scale=.62, do=[D('cheer', 'back', 2)]), 'k3': A('laugh', at=[2.0, 0, .2], face=0, scale=.62)}, RAW([-.5, 4.0, -5.6], [0, 4.0, 5], [-.4, 4.0, -4.8], f=60, S=9), [{'say': '...is 56!', 'on': 'teacher', 'at': 'comes+.15', 'dur': 1.2, 'sfx': False}, SF('whoosh', 0, .6), SF('thud', 'comes', .9)])
shot(99, 99, 'suburb', {'sam': A('happy', at=[-1.5, 0, 4], face=35, eyes='right'), 'miag': A('grin', at=[1.5, 0, 4], face=-10, scale=.8, do=[D('wave', 0, 2)])}, RAW([.5, 3.4, 15.6], [0, 3.8, 4], [.3, 3.4, 14.4], f=46, S=8), [SF('sparkle', 'mia', .6)], mood='golden')
shot(100, 102, 'suburb', {'sam': A('determined', at=[0, 0, 4], blink=False, do=[D('point', 'you\'re', 2)])}, RAW([-.8, 4.2, 10.4], [0, 4.4, 4], [-.3, 4.3, 7.9], [0, 4.5, 4], f=46, S=5), [SF('boom_low', 'only', .5)], mood='golden')
shot(103, 105, 'plaza', {'sam': A('nervous', at=[0, 0, 6.6], do=[D('pray', 0, 3)])}, RAW([0, 3.4, 15.2], [0, 4.2, 4], [0, 3.6, 12.6], f=52, S=9), [{'sticker': 'clock', 'at': 'five', 'pos': [.5, .17], 'size': .24}, *[SF('tick', 'five+%.2f' % (.05 + i * .35), 1) for i in range(3)]], hotbar='stay', crowd={'n': 14, 'rows': 2, 'center': [0, 0, 3.0], 'yaw': 0, 'spacing': 2.6, 'expr': 'nervous', 'do': [D('pray', 0, 4)]})
shot(106, 107, 'park', {'sam': A('surprised', at=[-1.9, 0, 5], face=30, do=[D('point', 0, 1.0, dir='up'), X('happy', 'is')]), 'mia': A('happy', at=[1.4, 0, 5], scale=.8, drop='is', do=[D('armsup', 0, .95), D('cheer', 'is+.1', 1)])}, RAW([0, 3.0, 18.4], [0, 5.2, 4], [0, 3.0, 17], [0, 4.6, 4], f=50, S=9), [SF('whoosh_long', 'she', .5), SF('boing', 'is', .8), SF('sparkle', 'is', .7)])
shot(108, 108, 'park', {'mia': A('grin', at=[0, 0, 5], scale=.8, do=[D('wave', 0, 2)])}, RAW([.5, 3.3, 11.4], [0, 3.5, 5], [.3, 3.4, 9.8], f=44, S=5), [SF('giggle', .1, .8)])
shot(109, 109, 'park', {'sam': HC['sam']('happy', [D('wave', 0, 2)]), 'mia': HC['mia']('grin', [D('wave', 0, 2)])}, RAW([0, 3.6, 19.4], [0, 5.0, 4], [0, 3.6, 18.4], f=50, S=11), [SF('cheer', 0, .5)], crowd={'n': 10, 'rows': 2, 'center': [0, 0, 2.6], 'yaw': 0, 'spacing': 2.5, 'expr': 'happy', 'do': [D('wave', 0, 3)]}, props=[PR('house', [0, 0, -5])])
shot(110, 110, 'park', {'sam': A('worried', at=[-1.2, 0, 6.2], face=2, do=[D('look', .1, 2, down=-.5), X('scared', .25)]), 'mia': A('worried', at=[1.2, 0, 6.3], face=-2, scale=.78, do=[D('look', .1, 2, down=-.5)])}, RAW([0, 3.8, 16.2], [0, 4.6, 5], [0, 3.8, 15.0], f=46, S=7), [SF('boom_low', 0, .3)])
shot(111, 113, 'park', {'sam': HC['sam']('scared', [X('shock', 'move-.1')]), 'mia': HC['mia']('scared', [X('shock', 'move-.1')])}, RAW([0, 3.7, 17.0], [0, 6.8, 0], [0, 3.5, 19.6], [0, 7.6, 0], f=60, S=14), [SF('riser', 0, .6), SF('impact', 'end-.1', .9)], hotbar=0, dof=0,
     props=[PR('house', [0, 0, -5]), TH([.6, 9.6, -2.6], size=3.1, wait=0, tap='end-.12', hover=6, lean=-16)], crowd={'n': 10, 'rows': 2, 'center': [0, 0, 2.6], 'yaw': 0, 'spacing': 2.5, 'expr': 'shock'})
story = {'title': "In This Town Don't Scroll", 'fps': 30, 'width': 720, 'height': 1280, 'tail': 0, 'style': {'caption': {'preset': 'bold'}, 'progress': {'y': .775}},
  'cast': {'sam': SAM, 'mia': MIA, 'miag': {**MIA, 'ghost': True}, 'mayor': MAYOR, 'teacher': TEACH, 'gran': GRAN, 'you': YOU, 'man': MANC, 'c1': {'preset': 'cop'}, 'c2': {'preset': 'cop'}, 'c3': {'preset': 'cop'},
    'k1': {'skin': '#f5cd30', 'top': 'stripes', 'shirt': '#e8352e', 'hair': 'pony', 'hairColor': '#b8412a', 'extras': ['lashes']}, 'k2': {'skin': '#8a5a36', 'top': 'hoodie', 'shirt': '#19b5a5', 'hair': 'curly', 'hairColor': '#1b1410'}, 'k3': {'skin': '#e9b98f', 'top': 'hoodie', 'shirt': '#8e44d6', 'hair': 'messy', 'hairColor': '#3b2716'}},
  'music': [{'at': 'c0', 'mood': 'tension'}, {'at': 'c15', 'mood': 'funny'}, {'at': 'c26', 'mood': 'happy'}, {'at': 'c37', 'mood': 'sad'}, {'at': 'c39', 'mood': 'mystery'}, {'at': 'c47', 'mood': 'spooky'}, {'at': 'c58', 'mood': 'sad'}, {'at': 'c61', 'mood': 'epic'}, {'at': 'c69', 'mood': 'mystery'}, {'at': 'c76', 'mood': 'tension'}, {'at': 'c80', 'mood': 'mystery'}, {'at': 'c91', 'mood': 'wonder'}, {'at': 'c100', 'mood': 'tension'}, {'at': 'c106', 'mood': 'happy'}, {'at': 'c110', 'mood': 'spooky'}],
  'shots': shots}
json.dump(story, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'story.json'), 'w'), indent=1)
print(len(shots), 'shots'); n = [i for s in shots for i in range(s['c'][0], s['c'][1] + 1)]; assert n == list(range(114)), [(a, b) for a, b in zip(n, range(114)) if a != b][:3]
