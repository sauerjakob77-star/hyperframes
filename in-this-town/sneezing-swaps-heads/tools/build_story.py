"""Writes story.json for "Sneezing Swaps Your Head"."""
import json, os
shots = []
def shot(a, b, set_, cast=None, cam=None, fx=None, **k):
    s = {'c': [a, b], 'set': set_}
    if set_ == 'park': s['setOpts'] = {'nofountain': True}
    if set_ == 'plaza': s['setOpts'] = {'open': True, 'nofountain': True}
    if set_ == 'classroom': s['setOpts'] = {'nodesks': True, 'board': 'NO SNEEZING!'}
    if set_ in ('suburb', 'school', 'plaza', 'park', 'downtown', 'farm'): s['extras'] = {'walkers': 0}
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
ROW = lambda n, z=0, yaw=0, **k: {'walkers': 0, 'crowd': {'n': n, 'rows': max(1, round(n / 7)), 'center': [0, 0, z], 'yaw': yaw, 'spacing': 2.8, **k}}
SH = lambda a, at, d=.4: {'shake': a, 'at': at, 'dur': d, 'sfx': False}
PUFF = lambda at, at0, **k: PR('pepper', at, at0=at0, **{'n': 1, 'clouds': 16, 'cloud': '#ffffff', 'reach': 2.4, 'wide': 2.6, 'dur': .5, 'life': .7, 'cs': 1.8, 'dir': [0, .5, .3], **k})

# looks: a person's head is described on its own so that it can sit on any body
SAM = {'preset': 'hero'}
SAMH = {'preset': 'hero'}
OLD = {'skin': '#f1c9a5', 'hair': 'bald', 'hat': 'top', 'hatColor': '#141418', 'oldman': True, 'extras': []}
MAYOR = {'preset': 'mayor', **OLD, 'shirt': '#6a2fb0', 'accent': '#ffd21f', 'chain': True}
MAYH = MAYOR
SAM_IN_SUIT = {**MAYOR, 'headSkin': '#f5cd30', 'hair': 'messy', 'hairColor': '#5a3a1e', 'hat': None, 'oldman': False}
MAYOR_IN_HOODIE = {**SAM, 'headSkin': '#f1c9a5', 'hair': 'bald', 'hat': 'top', 'hatColor': '#141418', 'oldman': True}
TEACH = {'top': 'sweater', 'shirt': '#e8457a', 'pants': '#33384a', 'hair': 'bun', 'hairColor': '#5a3a1e', 'skin': '#c58c5c', 'extras': ['glasses', 'lashes']}
GRAN = {'preset': 'grandpa', 'hat': None, 'oldman': True, 'extras': ['glasses']}
PI = 3.1416
# ---------------------------------------------------------------- hook: in frame 0 two heads are already flying
kids = {'kid1': A('shock', at=[-3.3, 0, 1.2], face=30, scale=.7, do=[D('armsup', 0, 9)]), 'kid2': A('shock', at=[3.5, 0, 1.4], face=-30, scale=.7, do=[D('panic', 0, 9)])}
shot(0, 1, 'classroom', {'teacher': A('shock', at=[-1.1, 0, 5.2], face=180, heads=[[0, None]], do=[POSE([-.7, 0, -.9], [-.7, 0, .9])]), **kids},
     RAW([.3, 3.6, -5.2], [0, 4.5, 6], [.1, 3.8, -4.2], f=60, S=9), [SF('sneeze5', 0, 1), SF('cork_pop', .03, .9), SF('hen3', .25, .7), SF('whoosh', 0, .5), SH(.12, 0)],
     props=[PR('table', [1.9, 0, 5.2]), PR('hen', [1.9, 2.7, 5.0], yaw=180, scale=.85, heads=[[0, None]], flap=1), PUFF([-1.1, 5.0, 5.6], -.12, dir=[0, .3, .2], clouds=8, cs=1.2, life=.45),
            PR('headfly', [0, 0, 0], who=TEACH, expr='shock', glow=.22, trail=False, rot0=[-.1, PI + .1, .25], tumble=[.1, .1, -.6], p0=[-.7, 5.9, .9], path=[[0, [-.45, 6.0, .7], .8, 'out'], [.8, [1.9, 5.4, 3.6], .78, 'in']], size=[[0, 1.25, .5]], s0=1.05),
            PR('headfly', [0, 0, 0], who='hen', rot0=[0, PI, -.3], tumble=[0, .4, 2.0], p0=[1.6, 5.6, 3.6], path=[[0, [1.35, 6.9, 3.7], .8, 'out'], [.8, [-1.1, 5.2, 5.0], .78, 'in']])])
TT = [[0, None], ['swaps', 'hen']]
shot(2, 2, 'classroom', {'teacher': A('shock', at=[-1.1, 0, 5.2], face=180, heads=[[0, 'hen']], do=[POSE([-.4, 0, -1.1], [-.4, 0, 1.1]), D('flinch', .35, .5)])},
     RAW([.5, 4.3, -3.4], [.3, 4.3, 6], [.35, 4.3, -2.6], f=56, S=8), [SF('cork_pop', 0, .8), SF('hen4', .25, 1)],
     props=[PR('table', [1.9, 0, 5.2]), PR('hen', [1.9, 2.7, 5.0], yaw=180, scale=.85, heads=[[0, TEACH, 'dizzy'], ['your', TEACH, 'shock']], flap=.6)])
shot(3, 4, 'classroom', None, RAW([.7, 4.8, -1.6], [0, 4.6, 5], [.4, 4.75, -.7], f=46, S=5.5), [ST('no', 'never', [.82, .13], .22), SF('hen1', 'chicken', .7)],
     props=[PR('table', [0, 0, 5.2]), PR('hen', [0, 2.7, 5.0], yaw=180, scale=1.0, heads=[[0, TEACH, 'worried'], ['sneeze', TEACH, 'shock']], flap=.4)])
shot(5, 7, 'farm', None, RAW([1.0, 3.4, 15.5], [0, 2.4, 6], [.6, 3.5, 14.4], [0, 2.3, 6], f=46, S=8), [SF('hen2', 0, .5), SF('pop', 'lays', .7), SF('pop', 'eggs', 1), SF('pop_small', 'eggs+0.2', .8), SF('pop_small', 'eggs+0.38', .8)],
     props=[PR('hen', [0, 0, 6], scale=1.25, nest=True, eggs=2, heads=[[0, TEACH, 'embarrassed'], ['lays', TEACH, 'strain'], ['eggs', TEACH, 'surprised']], lay=['lays', 'eggs', 'eggs+0.2', 'eggs+0.38']), PR('hen', [-4.4, 0, 3], yaw=30, scale=.8, peck=True), PR('hen', [4.6, 0, 3.4], yaw=-40, scale=.8, cluck=True)])
# ---------------------------------------------------------------- the zoo
ZOO = [PR('zoogate', [0, 0, -9]), PR('zoofence', [0, 0, -4], w=34)]
shot(8, 9, 'park', {'grandpa': A('happy', at=[-3.0, 0, 3.6], face=25, heads=[[0, 'own'], ['sneezed+0.12', None]], do=[D('look', 0, .4, yaw=0, down=-.3), D('sneeze', .1, .84)])},
     RAW([-1.4, 3.4, 20], [.4, 6.6, 0], [-1.0, 3.2, 18.4], f=64, S=17), [SF('sneeze1', 'sneezed-0.02', 1), SF('cork_pop', 'sneezed+0.12', .8), SH(.1, 'sneezed+0.1')],
     props=[*ZOO, PR('giraffe', [2.9, 0, .4], yaw=-20, scale=.95, heads=[[0, 'giraffe'], ['sneezed+0.16', None]]), PUFF([-3, 5, 4.4], 'sneezed+0.1'), PR('headfly', [0, 0, 0], who=GRAN, at0='sneezed+0.12', p0=[-3, 5.4, 3.8], path=[['sneezed+0.12', [-.4, 9.4, 4.6], .4, 'out']], tumble=[0, 1, -5]), PR('headfly', [0, 0, 0], who='giraffe', at0='sneezed+0.16', p0=[3.6, 13, 2.4], path=[['sneezed+0.16', [1.2, 13.6, 4], .4, 'out']], tumble=[0, 1, 4])])
shot(10, 10, 'park', {'grandpa': A('happy', at=[-3.0, 0, 3.6], face=10, heads=[[0, None], ['zoo+0.1', 'giraffe']], do=[POSE([-.5, 0, -1], [-.5, 0, 1])])},
     RAW([.4, 7.4, 19], [.2, 8.4, 0], [.2, 7.6, 17.6], f=64, S=18), [SF('whoosh', 0, .5), SF('cork_pop', 'zoo+0.1', .8), SF('cork_pop', 'zoo+0.18', .8)],
     props=[*ZOO, PR('giraffe', [2.9, 0, .4], yaw=-20, scale=.95, heads=[[0, None], ['zoo+0.18', GRAN, 'dizzy']]), PR('headfly', [0, 0, 0], who=GRAN, s0=1.1, size=[[0, 1.5, .4]], p0=[-.4, 9.4, 4.6], path=[[0, [2.4, 13.4, 3.4], .5, 'out']], tumble=[0, 1, -6], until='zoo+0.18'), PR('headfly', [0, 0, 0], who='giraffe', p0=[1.2, 12.6, 4], path=[[0, [-3.0, 5.2, 3.8], .42, 'in']], tumble=[0, 1, 5], until='zoo+0.1')])
shot(11, 12, 'park', None, RAW([.8, 11.8, 14.5], [0, 12.0, 1], [.2, 12.6, 11.4], [0, 12.4, 1], f=50, S=9), [SF('boing', 'half', .5)],
     props=[*ZOO, PR('giraffe', [0, 0, 0], scale=.95, heads=[[0, GRAN, 'surprised'], ['giraffe', GRAN, 'laugh']], sway=.09)])
shot(13, 13, 'park', {'grandpa': A('happy', at=[-3.3, 0, 5], face=15, scale=.95, heads=[[0, 'giraffe']], do=[D('dance', 0, 9)])}, RAW([.2, 3.2, 22], [-.4, 7, 0], [-.4, 3.4, 20.8], f=62, S=20), [ST('heart', 'loves', [.8, .16], .18)],
     props=[*ZOO, PR('giraffe', [-1.0, 0, -.6], yaw=35, scale=.95, walk=True, path=[[0, [2.6, 0, 1], 1.0, 'linear']], heads=[[0, GRAN, 'happy']])])
shot(14, 15, 'plaza', {'man': A('scared', at=[0, 0, 5.4], hold={'type': 'shaker'}, do=[D('armsup', 'arrested-0.15', 3), X('terrified', 'arrested')]), 'cop': A('angry', at=[-3.0, 0, 5.8], face=60, do=[D('point', 0, 3)]), 'cop2': A('angry', at=[3.0, 0, 5.8], face=-60, do=[D('point', 0, 3)])},
     RAW([.6, 3.8, 18.5], [0, 3.7, 5], [.3, 3.7, 15.8], f=48, S=11), [SF('siren', 0, .35), SF('chain_lock', 'arrested', .8), POP('ARRESTED!', 'arrested', '#ff3b30', (.5, .15), .14)], props=[PR('sign', [6.2, 0, .5], text='NO\nPEPPER', scale=1.6)])
# ---------------------------------------------------------------- Sam, Nugget and the mayor
NUG = lambda at, **k: PR('hen', at, **k)
shot(16, 16, 'suburb', {'sam': A('smile', at=[0, 0, 5], do=[D('wave', 0, 1.0)])}, RAW([.4, 5.0, 14.6], [0, 4.7, 5], [.2, 5.0, 13.6], f=48, S=9), [SF('hen4', .35, .4)], props=[NUG([0, 5.15, 4.9], scale=.72, sit=True)])
shot(17, 19, 'suburb', {'sam': A('happy', at=[-1.6, 0, 5], face=35, do=[D('point', 'chicken', 2, dir='right') if False else X('happy', 0), X('laugh', 'nugget')])}, RAW([.9, 5.0, 15.6], [.1, 4.5, 5], [.4, 4.8, 13.8], f=48, S=9), [SF('hen2', .2, .5), POP('NUGGET', 'nugget', '#ffd21f', (.5, .15), .16), ST('heart', 'friend', [.5, .3], .15, sfx='pop_small')],
     props=[PR('table', [1.7, 0, 5.0]), NUG([1.6, 2.7, 5.0], yaw=-15, scale=1.15, cluck=True, lay=[], path=[['nugget', [0, .9, 0], .16, 'out'], ['nugget+0.16', [0, 0, 0], .18, 'in']], flap=.25)])
FANS = lambda: {'kid1': A('happy', at=[-4.2, 0, 5.4], face=60, scale=.8, do=[D('cheer', 0, 9)]), 'kid2': A('grin', at=[4.2, 0, 5.4], face=-60, scale=.8, do=[D('wave', 0, 9)]), 'sam': A('happy', at=[-4.4, 0, 9.4], face=75, scale=.92, do=[D('clap', 0, 9)]), 'girl': A('happy', at=[4.4, 0, 9.4], face=-75, scale=.85, do=[D('clap', 0, 9)])}
shot(20, 21, 'school', {'mayor': A('smile', at=[0, 0, -3.5], do=[D('walk', 0, 1.6, to=[0, 0, 4.4]), D('wave', .1, 2)]), **FANS()}, RAW([2.0, 3.2, 22], [0, 4.8, 2], [1.2, 3.2, 20.4], f=54, S=16), [SF('cheer', 0, .25), SF('door_shut', 0, .5)], props=[PR('carpet', [0, 0, 5], w=4, d=26)])
shot(22, 23, 'school', {'mayor': A('smirk', at=[0, 0, 2.5], do=[D('walk', 0, 1.5, to=[0, 0, 5.2]), D('wave', 0, 2)]), **FANS()}, RAW([-1.4, 2.4, 15.5], [0, 4.3, 4], [-.8, 2.8, 14.6], f=52, S=11), [SF('camera', .1, .5), SF('camera', .55, .4), {'flash': .5, 'at': .1}, ][:2], props=[PR('carpet', [0, 0, 5], w=4, d=26)])
shot(24, 24, 'school', {'mayor': A('smirk', at=[0, 0, 5], do=[D('nod', 0, 1), {'eyes': 'right', 'at': 'ninety'}])}, RAW([.5, 5.0, 13.4], [0, 4.6, 5], [.2, 5.0, 11.8], f=46, S=5), [POP('90', 'ninety', '#ffd21f', (.5, .13), .24), SF('ding', 'ninety', .5)])
shot(25, 26, 'school', {'sam': A('happy', at=[-1.75, 0, 5], face=78, do=[POSE([-1.35, .3, 0], None, dur=9), D('nod', .1, 1)]), 'mayor': A('smirk', at=[1.75, 0, 5], face=-78, do=[POSE([-1.35, .3, 0], None, dur=9)])}, RAW([.7, 4.3, 15.8], [0, 3.9, 5], [.3, 4.2, 14.4], f=46, S=10), [SF('clap_1', 'shook', .5)])
shot(27, 28, 'school', {'mayor': A('evil', at=[0, 0, 5], do=[POSE([-1.5, .55, 0], [-1.5, -.55, 0], dur=9), X('surprised', 'blew')])}, RAW([.6, 5.0, 14.4], [0, 4.9, 5], [.2, 5.0, 12.2], f=46, S=7), [SF('wind', 'blew', .5), SF('swish', 'blew', .7), SF('sand_pour', 'pepper', .4)],
     props=[PR('pepper', [0, 4.8, 6.6], at0='blew', n=360, dir=[.05, -.06, 1], reach=3.4, wide=2.4, dur=.6, grain=.06, clouds=18, cs=1.5)])
shot(29, 29, 'school', {'sam': A('surprised', at=[0, 0, 5], do=[X('disgust', 'my'), D('flinch', 'my', .5), D('tremble', 'face', 2)])}, RAW([.5, 4.9, 12.8], [0, 4.8, 5], [.2, 4.9, 11.4], f=44, S=6), [ST('exclaim', 'my', [.82, .15], .16)],
     props=[PR('pepper', [0, 4.9, 8.4], at0=-.15, n=420, dir=[0, .02, -1], reach=2.8, wide=2.8, dur=.5, grain=.06, clouds=8, cs=1.5, life=1.8)])
def SNEEZE(who, look, word, body=None, **k): return None
shot(30, 30, 'school', {'sam': A('strain', at=[0, 0, 5], heads=[[0, 'own'], ['achoo+0.14', None]], do=[D('sneeze', -.62, 1.06), X('disgust', .1)])}, RAW([.4, 4.6, 16.0], [0, 4.8, 5], [.2, 4.5, 15.4], f=52, S=9), [SF('sneeze2', 'achoo+0.04', .5), SF('cork_pop', 'achoo+0.14', 1), SF('whoosh', 'achoo+0.16', .6), SH(.2, 'achoo+0.12', .5)],
     props=[PUFF([0, 5, 5.8], 'achoo+0.1', reach=3.4, wide=4), PR('headfly', [0, 0, 0], who=SAMH, expr='shock', at0='achoo+0.14', p0=[0, 5.3, 5.8], path=[['achoo+0.14', [.2, 5.4, 11.6], .75, 'out'], ['achoo+0.9', [.6, 8.6, 10], .5, 'in']], tumble=[0, 0, 1.1], trail=False), PR('pepper', [0, 5, 6], at0='achoo+0.12', n=200, clouds=0, dir=[0, .3, 1], reach=6, wide=5)])
AIR = [{'mood': 'day'}]
shot(31, 32, 'school', {'sam': A('shock', at=[-2.6, 0, 5], face=35, heads=[[0, None]], do=[POSE([-.5, 0, -1], [-.5, 0, 1])]), 'mayor': A('shock', at=[2.6, 0, 5], face=-20, heads=[[0, None], ['body', SAMH, 'dizzy']], do=[POSE([-.4, 0, -.8], [-.4, 0, .8])])}, RAW([-.3, 5.0, 20.5], [0, 5.6, 5], [.3, 5.0, 18.6], f=56, S=14), [SF('slidewhistle', 0, .5), SF('cork_pop', 'body', 1), SF('boing', 'body', .5)],
     props=[PR('headfly', [0, 0, 0], who=SAMH, p0=[-1.7, 8.6, 6.4], s0=1.35, path=[[0, [.6, 9.3, 6.4], .75, 'out'], ['landed', [2.6, 5.3, 5], 'body-0.02', 'in']][:1] + [['landed+0.1', [2.6, 5.3, 5], .62, 'in']], size=[['landed+0.1', 1, .6]], tumble=[0, 0, -2.6], until='body'), PR('headfly', [0, 0, 0], who=MAYH, expr='evil', p0=[2.0, 10.4, 4.4], s0=1.25, path=[[0, [-1.6, 11.2, 4.4], 1.8, 'linear']], tumble=[0, 0, 1.4])])
shot(33, 34, 'school', {'sam': A('shock', at=[0, 0, 5], heads=[[0, None], ['mine', MAYH, 'evil']], do=[POSE([-.5, 0, -1], [-.5, 0, 1], dur=1.1), D('handsonhips', 'mine+0.1', 3)])}, RAW([.6, 4.4, 16.4], [0, 5.2, 5], [.3, 4.6, 14.2], [0, 4.9, 5], f=48, S=9), [SF('whoosh', .1, .5), SF('cork_pop', 'mine', 1), SF('boom_low', 'mine+0.05', .5), SH(.1, 'mine')],
     props=[PR('headfly', [0, 0, 0], who=MAYH, expr='evil', p0=[-1.4, 10.6, 5.2], s0=1.2, path=[[0, [0, 9.6, 5], .4, 'out'], ['his', [0, 5.3, 5], .62, 'in']], size=[['his', 1, .5]], tumble=[0, 0, 0], rot0=[0, 0, .1], until='mine')])
shot(35, 36, 'school', {'mays': A('evil', at=[0, 0, 5], talk=['finally', 'laughed'], do=[D('laugh', .5, 3)])}, RAW([-.5, 4.1, 12.6], [0, 4.7, 5], [-.2, 4.3, 10.8], [0, 4.9, 5], f=46, S=6), [SF('boom_low', 0, .4)], mood='storm', exposure=2.1)
shot(37, 37, 'school', {'mays': A('laugh', at=[0, 0, 5], do=[D('jump', 'new', .5), D('jump', 'legs', .5), D('kick', 'legs+0.45', .5)])}, C('mays', 'full', 'static'), [SF('boing', 'new', .35), SF('boing', 'legs', .35), POP('NEW LEGS!', 'legs', '#ffd21f', (.5, .11), .14)])
shot(38, 39, 'school', {'mays': A('laugh', at=[1.0, 0, 6], face=90, do=[D('run', 0, 1.0, to=[11, 0, 3])]), 'sams': A('shock', at=[-1.8, 0, 5], face=70, do=[D('reach', .05, 4, both=True)])}, RAW([-1.8, 3.6, 18.5], [.3, 3.8, 5], [-1.4, 3.6, 17.6], [-.6, 3.8, 5], f=54, S=12), [SF('whoosh', .1, .5)])
# ---------------------------------------------------------------- Sam in the mayor's body
shot(40, 41, 'school', {'sams': A('confused', at=[0, 0, 5], do=[D('look', .1, .9, yaw=0, down=.5), POSE([-.7, .1, -.5], [-.7, -.1, .5], at='suit-0.3', dur=4, fade=.15), X('shock', 'suit')])}, C('sams', 'cowboy'), [SF('boop', 'suit', .5)])
shot(42, 42, 'school', {'sams': A('worried', at=[0, 0, 5], do=[D('look', 0, 3, yaw=0, down=.4)])}, RAW([.5, 3.9, 10.6], [0, 3.6, 5], [.2, 3.8, 9.6], f=42, S=5), [SF('coins', 'gold', .5), {'sparkle': [.5, .5], 'at': 'gold'}][:1])
shot(43, 44, 'school', {'sams': A('strain', at=[0, 0, 5], do=[D('crouch', 'terrible', 9), D('tremble', 0, 9), X('sob', 'knees')])}, RAW([.7, 2.6, 13.6], [0, 2.5, 5], [.3, 2.3, 11.8], [0, 2.4, 5], f=52, S=8), [SF('bone_crack', 'terrible', 1), SF('bone_crack', 'knees', 1), SF('wood_break', 'knees', .35), POP('CRACK!', 'knees', '#ff3b30', (.5, .13), .16, gain=.4), SH(.06, 'knees')])
CIT = lambda f, **k: {'cop': A(f, at=[-3.0, 0, 3.4], face=50, **k), 'lady': A(f, at=[3.0, 0, 3.4], face=-50, **k), 'kid1': A(f, at=[-5.0, 0, .6], face=50, scale=.8, **k), 'man': A(f, at=[5.0, 0, .6], face=-50, **k)}
shot(45, 48, 'plaza', {'sams': A('confused', at=[0, 0, 1.6], do=[D('walk', 0, 1.9, to=[0, 0, 5.4])]), **CIT('happy', do=[D('bow', .1, .7), D('wave', .9, 2)])}, RAW([1.2, 4.0, 21], [0, 3.8, 4], [.7, 3.9, 19.2], f=52, S=15), [SF('clap_1', 0, .2)])
shot(49, 51, 'plaza', {'sams': A('shock', at=[0, 0, 5], talk=['here', 'only'], do=[POSE([-2.5, .45, 0], [-2.5, -.45, 0], dur=1.1), D('facepalm', 'suit', 2), X('cringe', 'suit')]), 'cop': A('love', at=[-2.8, 0, 3.8], face=70, do=[D('look', 0, 9, yaw=0, down=.35), D('point', 'suit', 2)]), 'lady': A('love', at=[2.8, 0, 3.8], face=-70, do=[D('look', 0, 9, yaw=0, down=.35), D('clap', 'suit', 2, sfx=False)])}, RAW([.6, 4.4, 16.8], [0, 4.0, 5], [.2, 4.3, 15.4], f=48, S=10), [ST('sparkles', 'suit', [.5, .8], .16, sfx='sparkle')])
shot(52, 54, 'mayoroffice', {'sams': A('thinking', at=[2.4, 0, 3.4], face=205, do=[D('look', 0, 1, yaw=20), D('reach', 'found', .6), D('gasp', 'door', 1), X('shock', 'secret')])}, RAW([1.6, 4.4, 17.2], [-.6, 4.0, -4], [.8, 4.3, 14.6], [-1.0, 4.0, -4], f=56, S=16), [SF('switch', 'found', .7), SF('door_creak', 'secret-0.1', .9), SF('mystery', 'door', 0)][:2], props=[PR('bookdoor', [-2.0, 0, -5.9], open='secret-0.1', dur=.9, scale=1.1)])
PH = {'setOpts': {'photos': True}, 'exposure': .8}
shot(55, 57, 'mayoroffice', {'sams': A('shock', at=[0, 0, 2.6], face=180, do=[D('look', .2, 3, yaw=0, down=-.25)])}, RAW([.4, 4.4, 8.6], [0, 5.4, -6], [.2, 6.2, 19.0], [0, 8.2, -6], f=62, S=16), [SF('switch', 0, .5), SF('boom_low', 'hundred', .5), POP('100', 'hundred', '#ffd21f', (.5, .12), .22)], **PH)
FR = lambda i, x, **k: PR('photo', [x, 5.2, 0], i=i, w=3.2, **k)
shot(58, 59, 'mayoroffice', None, RAW([-3.6, 5.2, 7.0], [-3.4, 5.1, 0], [3.4, 5.2, 7.0], [3.6, 5.1, 0], f=50, S=7), [SF('swish_soft', 0, .5), SF('camera', 'same', .5), SF('camera', 'old', .5)], props=[FR(i, (i - 3) * 4.0) for i in range(7)], **PH)
shot(60, 61, 'mayoroffice', {'sams': A('worried', at=[0, 0, 3], do=[D('headshake', 0, 1), X('shock', 'ninety')])}, RAW([.6, 4.6, 11.6], [0, 4.6, 3], [.2, 4.7, 9.4], f=46, S=7), [], setOpts={'photos': True}, exposure=.95)
YR = [(2026, 3), (1926, 9), (1726, 12), (1526, 14), (1326, 19), (1126, 17)]
shot(62, 63, 'mayoroffice', {'sams': A('terrified', at=[22, 0, 1.4], face=200, scale=.9, do=[D('gasp', 'hundred', 1)])}, RAW([-1.0, 5.4, 9.5], [-.4, 5.1, 0], [18.8, 5.4, 9.2], [18.6, 5.1, 0], f=52, S=9), [SF('whoosh_long', 0, .5), SF('gasp_hit', 'hundred', .7), POP('900', 'hundred', '#ff3b30', (.5, .11), .24)], props=[PR('photo', [i * 3.75, 5.2, 0], i=k, w=2.8, year=y) for i, (y, k) in enumerate(YR)], set='studio', setOpts={'color': '#4a2c5e'}, exposure=1.0)
# ---------------------------------------------------------------- the cannon
shot(64, 66, 'plaza', {'sams': A('determined', at=[0, 1.0, 5], talk=['so', 'mayor'], do=[D('slam', 'first', 1.0, times=2, sfx=False), D('handsonhips', 'mayor', 3)])}, RAW([1.0, 3.6, 17.5], [0, 4.3, 5], [.5, 3.9, 15.4], [0, 4.7, 5], f=50, S=11), [SF('gavel_hit', 'first', .9), SF('gavel_hit', 'order', .9)], props=[PR('podium', [0, 1.0, 6.4]), PR('carpet', [0, .5, 5], w=9, d=5), PR('sign', [-5.4, 0, 1], text='TOWN\nHALL', scale=1.5)])
shot(67, 69, 'plaza', {'sams': A('furious', at=[0, 0, 5], tint=None, talk=['bring', 'all'], do=[D('point', 0, 1.0), D('armsup', 'all', 2)]), 'cop': A('shock', at=[-3.4, 0, 3], do=[D('salute', .1, 1.2)]), 'cop2': A('shock', at=[3.4, 0, 3], do=[D('salute', .1, 1.2)])}, RAW([.5, 3.0, 14.8], [0, 4.4, 5], [.2, 3.4, 12.6], [0, 4.6, 5], f=52, S=8), [SF('boom_low', 'all', .4), SH(.08, 'all')])
CAN = lambda **k: PR('cannon', [0, 0, -1], **k)
PILE = [PR('pepperpile', [-7.4, 0, -4], r=4.2, h=4), PR('pepperpile', [7.6, 0, -5], r=4.4, h=4.4)]
shot(70, 72, 'plaza', {'cop': A('focused', at=[-5.0, 0, 5.4], face=150, do=[D('throw', 0, .5), D('throw', .55, .5), D('throw', 1.1, .5)]), 'cop2': A('focused', at=[5.0, 0, 5.4], face=-150, do=[D('throw', .25, .5), D('throw', .8, .5)])}, RAW([1.8, 4.2, 23], [0, 7.4, -1], [1.0, 4.6, 21.4], f=60, S=20), [SF('sand_pour', 0, .8), *[SF('thud', .42 + i * .28, .45) for i in range(5)]],
     props=[CAN(pitch=84), *PILE, *[PR('pepperbag', [0, 0, 0], p0=[s * 4.4, 4, 5], path=[[.05 + i * .28, [s * 1.6, 15.5, 1.5], .3, 'out'], [.35 + i * .28, [.2, 9.6, -.3], .24, 'in']], roll=[[0, 200 * s, 1.6]], until=.6 + i * .28, scale=.9) for i, s in enumerate([-1, 1, -1, 1, -1])], PR('pepper', [0, 16, -.4], mode='pour', h=6.5, n=300, grain=.16, at0=0)])
shot(73, 73, 'plaza', None, RAW([3.4, 1.4, 12.5], [0, 6.2, -1], [2.8, 1.4, 11.8], f=62, S=13), [SF('fuse_burn', 0, .5), SF('tick', 'three', .8), POP('3', 'three', '#ffd21f', (.5, .13), .28)], props=[CAN(lit=0, pitch=76, fire=1.75), *PILE])
shot(74, 74, 'plaza', {'sams': A('nervous', at=[0, 0, 5], do=[D('tremble', 0, 2)])}, RAW([.4, 4.6, 12.6], [0, 4.7, 5], [.2, 4.6, 11.4], f=46, S=7), [SF('fuse_burn', 0, .4), SF('tick', 'two', .8), POP('2', 'two', '#ffd21f', (.5, .13), .28)])
shot(75, 75, 'plaza', None, RAW([1.4, 5.0, 8.0], [0, 3.8, 0], [1.0, 4.8, 7.0], f=50, S=7), [SF('fuse_burn', 0, .6), SF('tick', 'one', .8), POP('1', 'one', '#ff3b30', (.5, .13), .28)], props=[CAN(lit=-1.2, pitch=76, fire=.42), *PILE])
shot(76, 76, 'plaza', None, RAW([2.2, 2.6, 24], [0, 9.5, -1], [2.6, 2.6, 26], [0, 12, -1], f=64, S=24), [SF('cannon_shot', 0, 1), SH(.4, .02, .7), {'flash': .7, 'at': .02}][:2], props=[CAN(fire=.02, pitch=80), *PILE])
FALL = lambda **k: PR('pepper', [0, 0, 4], **{'mode': 'fall', 'at0': -6, 'n': 420, 'w': 30, 'd': 18, 'h': 15, 'grain': .13, **k})
shot(77, 78, 'plaza', None, RAW([.9, 5.6, 21], [0, 4.0, 4], [.5, 5.2, 18.6], f=56, S=15), [SF('sneeze1', 'town', .4), SF('sneeze4', 'town+0.3', .5), SF('sneeze3', 'sneezed-0.05', .8), SF('sneeze6', 'sneezed+0.05', .7), SF('sneeze5', 'sneezed+0.14', .7), SF('cork_pop', 'sneezed+0.15', .8), SF('cork_pop', 'sneezed+0.27', .7), SF('cork_pop', 'sneezed+0.36', .7), SH(.15, 'sneezed+0.1', .5)],
     props=[FALL(), PR('headstorm', [0, 0, 5], n=60, w=18, d=7, at0='sneezed+0.14', spread=.4, v=17, k=1)], extras=ROW(14, 4, 0, expr='disgust', do=[{'do': 'sneeze', 'at': 0, 'dur': 1.12, 'expr': 'strain'}], heads=[[0, 'own'], ['sneezed+0.12', None]], hspread=.4))
shot(79, 79, 'plaza', None, RAW([1.0, 2.6, 24], [0, 15, -4], [.6, 2.8, 22.5], [0, 19, -4], f=70, S=34), [SF('popcorn', 0, 1), SF('whoosh_long', 0, .5), POP('1000', 'thousand', '#ffd21f', (.5, .12), .22)], props=[PR('headstorm', [0, 0, -4], n=1000, w=54, d=40, at0=-.7, spread=1.0, v=26, k=1.15, seed=5, tum=.5)], extras=ROW(14, 4, 0, heads=[[0, None]], do=[{'do': 'panic', 'at': 0, 'dur': 5, 'sfx': False}]))
shot(80, 81, 'suburb', None, RAW([1.5, 50, 20], [0, 22, -6], [.6, 58, 17], [0, 22, -7], f=66, S=36), [SF('popcorn', 0, 1), SF('hen3', .3, .3)], props=[PR('headstorm', [0, 4, -4], n=1000, w=64, d=52, at0=-1.0, spread=1.3, v=30, k=1.3, seed=8, tum=.35, tilt=-.8)])
shot(82, 82, 'skyisland', None, RAW([.3, 64, 16], [0, 65, 0], [0, 64.4, 14], f=58, S=16), [SF('popcorn', .3, 1), SF('pop', .1, .5)], props=[PR('headstorm', [0, 55, -2], n=90, w=17, d=13, at0=-2, spread=1.2, v=19, g=17, loop=2.3, k=1.45, seed=3, turn=.1, tum=.16), PR('popcorn', [0, 56, 2], n=46, w=15, d=8, h=13, k=.95)])
# ---------------------------------------------------------------- the coop
shot(83, 83, 'farm', {'sams': A('sus', at=[0, 0, 5], do=[POSE([-2.35, .55, 0], None), {'eyes': 'left', 'at': 0}, {'eyes': 'right', 'at': .35}])}, C('sams', 'medium'), [ST('question', 'mayor', [.82, .15], .18)])
COOP = [PR('coop', [0, 0, 0]), PR('hen', [-2.9, 3.2, -1.7], scale=.62, sit=True, yaw=15), PR('hen', [2.9, 3.2, -1.7], scale=.62, sit=True, yaw=-15, cluck=True), PR('hen', [-3.0, .55, 1.4], scale=.72, peck=True, yaw=40)]
shot(84, 86, 'farm', {'mays': A('nervous', at=[-.2, .5, .2], scale=.92, do=[D('crouch', 0, 9), {'eyes': 'left', 'at': .1}, {'eyes': 'right', 'at': .7}])}, RAW([2.2, 4.4, 19], [0, 4.2, 0], [.7, 3.6, 12.0], [0, 3.5, 0], f=52, S=14), [SF('hen2', 0, .5), SF('boop', 'coop', .5)], exposure=1.35, props=[*COOP, PR('hen', [2.5, .55, 1.6], scale=.95, yaw=-35)])
shot(87, 87, 'farm', {'mays': A('worried', at=[-1.2, .5, .6], scale=.92, do=[D('crouch', 0, 9), D('look', .1, 2, yaw=0, down=-.3), X('disgust', 'mistake')])}, RAW([.7, 4.0, 11.4], [.2, 3.6, .6], [.4, 3.8, 9.6], f=46, S=8), [SF('sand_pour', 0, .25), SF('hen4', 'mistake', .5)], exposure=1.35, props=[*COOP, PR('hen', [1.7, .55, 1.2], scale=1.05, yaw=-25, cluck=True), FALL(n=160, w=9, d=7, h=8, grain=.09)])
HP = [1.75, 4.0, 1.5]
shot(88, 88, 'farm', {'mays': A('strain', at=[-1.2, .5, .6], scale=.92, heads=[[0, 'own'], ['achoo+0.16', None]], do=[D('sneeze', -.7, 1.16)])}, RAW([.6, 4.4, 13.6], [.2, 4.4, .6], [.4, 4.3, 12.6], f=52, S=10), [SF('sneeze4', 'achoo+0.02', .5), SF('cork_pop', 'achoo+0.16', 1), SF('hen3', 'achoo+0.3', .8), SH(.18, 'achoo+0.14', .5)],
     exposure=1.35, props=[*COOP, PUFF([-1.2, 5, 1.6], 'achoo+0.12', reach=3, wide=3.6), PR('hen', [1.7, .55, 1.2], scale=1.05, yaw=-25, heads=[[0, 'hen'], ['achoo+0.24', None]], flap=1),
            PR('headfly', [0, 0, 0], who=MAYH, at0='achoo+0.16', p0=[-1.2, 5.2, 1.2], path=[['achoo+0.16', [-.9, 5.0, 6.4], .6, 'out'], ['achoo+0.78', [.5, 5.7, 5], .7, 'sine']], tumble=[0, 0, -1.2], trail=False), PR('headfly', [0, 0, 0], who='hen', at0='achoo+0.24', p0=[1.7, 3.6, 1.8], path=[['achoo+0.24', [1.9, 6.4, 3.6], .5, 'out'], ['achoo+0.78', [-.9, 7.2, 3], .7, 'sine']], tumble=[0, 0, 2])])
shot(89, 90, 'farm', {'mays': A('shock', at=[-1.4, .5, .4], scale=.92, heads=[[0, None], ['landed', 'hen']], do=[D('panic', 'landed', 3)])}, RAW([1.6, 3.9, 11.6], [.7, 3.6, 1], [1.5, 3.8, 9.6], [1.4, 3.6, 1], f=50, S=8), [SF('cork_pop', 'landed', .7), SF('cork_pop', 'nugget-0.1', 1), SF('hen1', 'nugget+0.15', .7), POP('HA HA!', 'nugget+0.1', '#ffd21f', (.5, .13), .15, gain=.4)],
     exposure=1.35, props=[*COOP, PR('hen', [1.7, .55, 1.2], scale=1.15, yaw=-8, heads=[[0, None], ['nugget-0.1', MAYH, 'shock'], ['nugget+0.35', MAYH, 'furious']], flap=.5), PR('headfly', [0, 0, 0], who='hen', p0=[-.6, 7.6, 2], path=[[0, [-1.4, 5.0, .4], .34, 'in']], tumble=[0, 0, 3], until='landed'), PR('headfly', [0, 0, 0], who=MAYH, p0=[.8, 7.4, 3.4], path=[[0, [1.5, 7.0, 3], .5, 'sine'], ['landed', [1.7, 3.7, 1.8], 'x', 'in']][:1] + [['landed', [1.7, 3.7, 1.8], .8, 'in']], tumble=[0, 0, 0], rot0=[0, 0, -.2], until='nugget-0.1')])
shot(91, 92, 'farm', {'sams': A('strain', at=[-2.0, 0, 5], face=15, heads=[[0, 'own'], ['sneezed+0.42', None]], do=[D('sneeze', 0, 1.0)]), 'mays': A('smile', at=[2.2, 0, 5], face=-10, heads=[[0, 'hen'], ['sneezed+0.46', None]], do=[D('shrug', .2, 1)])}, RAW([.5, 4.3, 17], [0, 4.9, 5], [.3, 4.3, 16], f=52, S=11), [SF('sneeze2', 'sneezed+0.3', .9), SF('cork_pop', 'sneezed+0.42', 1), SF('hen3', 'sneezed+0.5', .5), SH(.12, 'sneezed+0.4')],
     props=[PUFF([-2, 5.0, 6], 'sneezed+0.4', clouds=9, cs=1.2, life=.45), PR('headfly', [0, 0, 0], who=SAMH, at0='sneezed+0.42', p0=[-2, 5.4, 5.4], path=[['sneezed+0.42', [.6, 8.2, 7], .5, 'out'], ['sneezed+0.9', [2.0, 7, 6], .4, 'in']], tumble=[0, 0, -4], expr='surprised'), PR('headfly', [0, 0, 0], who='hen', at0='sneezed+0.46', p0=[2.2, 5.4, 5.4], path=[['sneezed+0.46', [-.6, 7.4, 5], .5, 'out'], ['sneezed+0.95', [-2, 6, 5], .35, 'in']], tumble=[0, 0, 4])])
shot(93, 94, 'farm', {'sam': A('surprised', at=[0, 0, 5], do=[D('look', 0, .5, yaw=0, down=.4), X('laugh', 'me'), D('cheer', 'me', 3)])}, C('sam', 'cowboy'), [SF('cork_pop', 0, .8), SF('ding', 'me', .7), {'burst': [.5, .4], 'at': 'me'}][:2])
# ---------------------------------------------------------------- afterwards
QU = {k: A('smile', at=[x, 0, z], face=180, heads=[[0, None]], do=[d]) for k, x, z, d in [('kid1', -4.6, 9.0, D('wave', .3, 9)), ('man', -1.7, 10.2, D('shrug', .2, 9)), ('lady', 1.6, 9.4, D('point', .4, 9, dir='forward')), ('kid2', 4.6, 9.8, D('panic', 0, 9))]}
shot(95, 97, 'plaza', QU, RAW([1.2, 5.4, 25], [0, 6.2, 0], [.6, 5.6, 21.5], [0, 6.0, 0], f=54, S=22), [SF('murmur', 0, .6), SF('hen4', 'days', .4), ST('calendar', 'three', [.84, .14], .17, text='3')], props=[PR('headshelf', [0, 0, 1], rows=3, n=7)])
shot(98, 99, 'suburb', {'mia': A('happy', at=[2.6, 8.0, 4.2], scale=.72, base='sit', seat=0, face=20, do=[D('armsup', 0, 9)])}, RAW([-2.6, 5.0, 25], [.8, 8.6, 3], [-1.6, 6.2, 22.5], [1.0, 9.2, 3], f=60, S=21), [SF('giggle', .1, .5), SF('crunch', 'giraffe', .5)], props=[PR('giraffe', [1.6, 0, 5], yaw=-28, heads=[[0, GRAN, 'laugh'], ['giraffe', GRAN, 'happy']], walk=True, sway=.08)])
shot(100, 102, 'farm', None, RAW([.9, 4.0, 17.0], [0, 2.9, 6], [.5, 3.8, 15.2], [0, 2.9, 6], f=46, S=8), [SF('hen1', 0, .5), SF('pop', 'egg', 1), SF('hen4', 'day', .6)], props=[PR('hen', [0, 0, 6], scale=1.25, nest=True, heads=[[0, MAYH, 'angry'], ['lays', MAYH, 'strain'], ['egg', MAYH, 'shock'], ['day', MAYH, 'furious']], eggs=2, lay=['egg']), PR('hen', [4.3, 0, 4], yaw=-40, scale=.8, cluck=True), PR('hen', [-4.3, 0, 4], yaw=40, scale=.8, cluck=True)])
shot(103, 104, 'mayoroffice', {'nugm': A('smile', at=[0, 0, 3.4], heads=[[0, 'hen']], do=[D('handsonhips', 'suit-0.2', 3), D('nod', 0, 1)])}, RAW([.7, 3.6, 14.6], [0, 4.0, 3.4], [.3, 4.0, 12.0], [0, 4.1, 3.4], f=42, S=9), [SF('hen2', 0, .6), SF('coins', 'suit', .4)])
shot(105, 107, 'plaza', {'nugm': A('smile', at=[0, 1.0, 3], heads=[[0, 'hen']], do=[D('wave', 0, 1), D('armsup', 'ever', 3)]), 'sam': A('laugh', at=[-3.3, 0, 4.4], do=[D('cheer', 0, 9)]), 'mia': A('happy', at=[3.6, 0, 4], scale=.75, do=[D('cheer', 0, 9)])}, RAW([1.4, 4.4, 24], [0, 4.6, 3], [.6, 4.6, 19.0], [0, 4.6, 3], f=50, S=18), [SF('cheer', 0, .28), SF('hen3', 'had', .3), ST('crown', 'best', [.5, .14], .2)], props=[PR('podium', [0, .4, 5.0]), PR('carpet', [0, .5, 3], w=9, d=5)], extras=ROW(14, -2.5, 0, do=[{'do': 'cheer', 'at': 0, 'dur': 9}]))
shot(108, 110, 'suburb', {'sam': A('proud', at=[-3.4, 0, 6.6], face=60, hold={'type': 'suitcase'}, do=[D('walk', 0, 1.6, to=[.2, 0, 7.6], face=20), D('wave', .5, 1.2, arm='L')])}, RAW([-.6, 3.8, 21], [-.4, 3.7, 6], [.4, 3.8, 19.4], [.3, 3.7, 6], f=52, S=13), [SF('pop_small', 'another', .5)], props=[PR('sign', [3.0, 0, 3.0], text='NEXT\nTOWN', scale=1.7, bg='#2fae5a', border='#ffffff', color='#ffffff'), PR('hen', [-5.4, 0, 6.6], yaw=60, scale=.01)][:1])
shot(111, 112, 'suburb', {'sam': A('smirk', at=[0, 0, 6], hold={'type': 'tissuebox'}, heads=[[0, 'own'], ['tissues+1.24', None]], do=[POSE([-.92, .42, 0], None, dur=1.15), X('wink', 'tissues'), X('strain', 'tissues+0.55'), D('sneeze', 'tissues+0.42', 1.1)])}, RAW([.5, 4.6, 14.4], [0, 4.4, 6], [.2, 4.6, 12.4], f=46, S=7), [SF('inhale', 'tissues+0.5', .8), SF('sneeze3', 'tissues+1.12', 1), SF('cork_pop', 'tissues+1.24', 1), SH(.15, 'tissues+1.2')],
     props=[PUFF([0, 5, 5], 'tissues+1.2', clouds=8, cs=1.2), PR('headfly', [0, 0, 0], who=SAMH, at0='tissues+1.24', p0=[0, 5.4, 6.6], path=[['tissues+1.24', [.1, 4.9, 9.4], .3, 'out']], trail=False)])
story = {
  'title': 'In This Town, Sneezing Swaps Your Head', 'fps': 30, 'width': 720, 'height': 1280, 'tail': .75,
  'style': {'caption': {'preset': 'bold'}},
  'cast': {'sam': SAM, 'mayor': MAYOR, 'sams': SAM_IN_SUIT, 'mays': MAYOR_IN_HOODIE, 'nugm': MAYOR, 'teacher': TEACH, 'grandpa': GRAN, 'mia': {'preset': 'sister'}, 'cop': {'preset': 'cop'}, 'cop2': {'preset': 'cop', 'skin': '#e9b98f'},
    'girl': {'preset': 'girl'}, 'lady': {'preset': 'mom'}, 'man': {'skin': '#8a5a36', 'top': 'plaid', 'shirt': '#2fae5a', 'pants': '#6b4a2b', 'hair': 'short', 'hairColor': '#1b120c', 'extras': ['stache']},
    'kid1': {'skin': '#f5cd30', 'top': 'stripes', 'shirt': '#e8352e', 'hair': 'pony', 'hairColor': '#b8412a', 'extras': ['lashes']}, 'kid2': {'skin': '#e9b98f', 'top': 'hoodie', 'shirt': '#8e44d6', 'hair': 'messy', 'hairColor': '#3b2716'}},
  'music': [{'at': 'c0', 'mood': 'funny'}, {'at': 'c20', 'mood': 'happy'}, {'at': 'c27', 'mood': 'tension'}, {'at': 'c35', 'mood': 'spooky'}, {'at': 'c40', 'mood': 'funny'}, {'at': 'c52', 'mood': 'mystery'}, {'at': 'c60', 'mood': 'spooky'}, {'at': 'c64', 'mood': 'epic'}, {'at': 'c76', 'mood': 'chase'}, {'at': 'c83', 'mood': 'mystery'}, {'at': 'c88', 'mood': 'funny'}, {'at': 'c103', 'mood': 'happy'}],
  'shots': shots}
json.dump(story, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'story.json'), 'w'), indent=1)
print(len(shots), 'shots'); n = [i for s in shots for i in range(s['c'][0], s['c'][1] + 1)]; assert n == list(range(113)), [(a, b) for a, b in zip(n, range(113)) if a != b][:3]
