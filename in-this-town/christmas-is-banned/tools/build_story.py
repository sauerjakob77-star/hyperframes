"""Writes story.json for "Christmas Is Banned"."""
import json, os
shots = []
def shot(a, b, set_, cast=None, cam=None, fx=None, **k):
    s = {'c': [a, b], 'set': set_}
    if set_ in ('suburb', 'school'): s['setOpts'] = {'snow': True}; s['extras'] = {'walkers': 0}; s['mood'] = 'night'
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
SW = [0, .3, 3.6]; DARK = {'dark': True}
LIGHT = lambda **k: {'type': 'tinylight', **k}
ER = lambda aim=((0, 0, .1),), at=(0, 0, -26), **k: PR('eraser', list(at), aim=[list(a) for a in aim], **k)
# ---------------------------------------------------------------- hook
shot(0, 1, 'suburb', {'neighbor': A('happy', at=[-1.3, .3, 3.9], do=[D('cheer', 0, 2, sfx=False)])}, C('neighbor', 'cowboy', angle='low', look=[.5, 1.2, 0], amount=.1), [POP('CHRISTMAS', 0, '#ff4d4d', size=.13), SF('sleigh', 0, .8)], xmas={'all': 0}, props=[PR('xtree', [3.4, 0, -1.4])])
shot(2, 2, 'suburb', {'neighbor': A('shock', at=[-1.3, .3, 3.9], do=[D('panic', .1, 1.2)])}, C('neighbor', 'cowboy', angle='low', look=[.5, 1.2, 0], amount=.1), [{'stamp': {'text': 'BANNED', 'y': .12}, 'at': 'banned', 'gain': .55}, SF('night_hit', 0, .5)], xmas=DARK, props=[PR('xtree', [3.4, 0, -1.4], lit=False)])
shot(3, 4, 'suburb', {'neighbor': A('grin', at=[-.6, .3, 3.6], face=25, hold=LIGHT(on='light', light=9, color='#ffd21f', up=True), do=[D('hold', 0, 3, up=True)])}, RAW([-1.6, 3.0, 14.6], [-.9, 4.3, 3.6], [-1.5, 3.0, 13.6], f=42, S=8), [SF('click', 'light', .8)], xmas=DARK)
shot(5, 6, 'suburb', {}, RAW([-3, 1.6, 17], [0, 12, -12], [-2, 1.4, 14], [0, 15, -16], f=62, S=30), [SF('servo', 0, .7), {'shake': .09, 'at': 'giant', 'gain': .6}], xmas=DARK, props=[ER([[0, -70, .1], ['giant-0.4', -14, .7]], beam=True)])
shot(7, 8, 'suburb', {'neighbor': A('terrified', at=[0, .3, 3.6], do=[D('panic', 0, 2), {'do': 'hide', 'at': 'off'}], hold=LIGHT(light=7, off='off'))}, C([0, 3.6, 3.6], 'full', angle='low', move='static'), [SF('erase', 'wipes', .9), {'shake': .1, 'at': 'off', 'sfx': False}], xmas=DARK, props=[PR('eraserblock', [-9, 0, 5.4], move={'to': [9, 0, 5.4], 'at': 'wipes-0.05', 'dur': 1.15}), PR('crumbs', [0, .3, 4.2], **{'from': 'off'})])
shot(9, 9, 'suburb', {}, RAW([.6, 2.2, 9.2], [0, 1.35, 4], [.4, 2.0, 7.9], f=36, S=4), [SF('click', 'light', .6)], xmas=DARK, props=[PR('tinylight', [0, .75, 4], scale=1.25, on='light', light=5, em=1.0)])
shot(10, 10, 'suburb', {'girl': A('scared', at=SW, do=[D('tremble', 0, 2)])}, C('girl', 'close'), [], xmas=DARK)
shot(11, 11, 'suburb', {}, RAW([.4, 3.4, 10], [0, 1.0, 4], [.2, 2.8, 8.4], f=40, S=5), [POP('GONE', 'Gone', '#ff4d4d', (.5, .2), .22, gain=.6), SF('poof', 'Gone', .6)], xmas=DARK, props=[PR('crumbs', [0, .3, 4]), PR('tinylight', [.9, .75, 4.4], on=False, scale=1.1)])
# ---------------------------------------------------------------- the dark town
shot(12, 13, 'suburb', None, RAW([4, 27, 27], [0, 11, -20], [2, 25, 23], f=56, S=34), [ST('calendar', 'December', [.2, .15], .26, text='DEC')], xmas=DARK, props=[ER([[0, -40, .1], [.1, 25, 1.2]], beam=True)])
shot(14, 15, 'living_room', {'sam': A('worried', 'sofa'), 'mom': A('sad', 'sofa2', offset=[0, 0, .6], do=[X('scared', 'dark')])}, C('sam', 'cowboy', **{'from': 'front-right'}), [], mood='night')
shot(16, 17, 'suburb', {'cop1': A('angry', at=[-3, .3, 3.2], face=25, do=[D('grab', 'arrested-0.2', 1.5)]), 'cop2': A('furious', at=[3, .3, 3.2], face=-25, do=[D('point', 0, .6), D('grab', 'arrested-0.2', 1.5, arm='L')])}, C([0, 3.4, 4], 'full'), [{'stamp': {'text': 'ARRESTED', 'y': .2}, 'at': 'arrested', 'gain': .5}], xmas=DARK, mood='overcast', props=[PR('snowman', [0, .3, 4])])
shot(18, 20, 'suburb', {'santa': A('sad', at=[-1.7, 0, 13.4], face=20, hold='sponge', do=[D('wave', 0, 1.6), X('worried', 'wash')])}, RAW([.4, 3.4, 27], [-.7, 4.9, 9], [.2, 3.2, 25], f=54, S=12), [SF('steam', 0, .5)], xmas=DARK, mood='overcast', props=[PR('carwash', [0, 0, 8]), PR('car', [.6, 0, 9.6], color='#ffd21f', yaw=-90)])
# ---------------------------------------------------------------- sam and dad
shot(21, 22, 'suburb', {'sam': A('smile', at=SW, do=[D('wave', 0, 1)])}, C('sam', 'medium', **{'from': 'front-left'}), [], xmas=DARK, mood='overcast')
PORCH = [1.5, .5, -3.6]
shot(23, 24, 'suburb', {'dad': A('smile', at=[-.4, .5, -3.5], face=10, hold=LIGHT(on=False, up=True), do=[D('hold', .2, 3, up=True)])}, RAW([1.6, 2.6, 11.5], [-.4, 3.9, -3.5], [1.2, 2.7, 10], f=46, S=10), [POP('3 YEARS AGO', 0, '#7fdcff', pos=(.5, .08), size=.1, sfx='whoosh', gain=.6)], xmas=DARK, **{'in': 'flash'})
shot(25, 26, 'suburb', {'dad': A('grin', at=[-.4, .5, -3.5], face=15, hold=LIGHT(on='light', light=8, up=True), do=[D('hold', 0, 3, up=True), X('happy', 'light')])}, RAW([-1.2, 3.4, 7.2], [-.8, 4.5, -3.5], [-1.1, 3.4, 6.2], f=42, S=8), [SF('click', 'light', .8), SF('silent_a', 'light+0.1', .8)], xmas=DARK)
shot(27, 27, 'suburb', {'dad': A('happy', at=[-1.3, .5, -3.4], face=30, hold=LIGHT(light=9)), 'sam': A('love', at=[1.2, .5, -3.2], face=-25, scale=.72)}, C(['dad', 'sam'], 'full', look=[0, .5, 0]), [ST('heart', 'me', [.5, .16], .2, sfx='pop_small')], xmas=DARK)
shot(28, 28, 'suburb', {'sam': A('surprised', at=[0, .5, -4], scale=.72, do=[D('run', 0, .65, to=[0, .3, .6], face='front')])}, C([0, 2.4, 0], 'full', move='static'), [], xmas=DARK, mood='golden')
shot(29, 29, 'suburb', {'sam': A('sad', at=[0, .3, .8], scale=.72, eyes='down', do=[X('cry', 'erased')])}, RAW([1.2, 4.6, 10.4], [.1, 2.6, 1.2], [1.0, 4.2, 9.2], f=44, S=7), [ST('broken', 'erased', [.82, .13], .22, gain=.45)], xmas=DARK, mood='golden', props=[PR('crumbs', [.2, .32, 2.6]), PR('tinylight', [1.3, .7, 2.9], on=False)])
# ---------------------------------------------------------------- the present
BED = {'raised': True}
shot(30, 31, 'bedroom', {'sam': A('asleep', 'bed')}, RAW([2.6, 6.2, .6], [-2.3, 2.2, -4.4], [2.0, 5.8, -.1], f=56, S=7), [POP('CHRISTMAS EVE', 'Christmas', '#7fdcff', size=.1, sfx='sleigh', gain=.6)], mood='night', setOpts=BED)
shot(32, 34, 'bedroom', {'sam': A('asleep', 'bed')}, RAW([5.2, 1.7, .6], [-1.4, 1.35, -2.2], [3.6, 1.4, .2], [-1.4, 1.15, -2.2], f=44, S=6), [SF('sparkle', 'present', .8), {'sparkle': [-1.1, .9, -1.8], 'at': 'present', 'sfx': False}], mood='night', setOpts=BED, props=[PR('gift', [-1.1, 0, -1.9], scale=.62, yaw=20, **{'from': 'present'})])
shot(35, 36, 'bedroom', {'sam': A('confused', at=[1.4, 0, .4], do=[D('pose', 0, 3, pose={'aL': [-1.25, 0, .05], 'aR': [-1.25, 0, -.05]}), {'eyes': 'down', 'at': 0}])}, C('sam', 'medium', look=[0, -.2, 0], amount=.12), [ST('question', 'name', [.8, .16], .2), ST('no', 'card', [.2, .16], .2)], mood='night', setOpts=BED, props=[PR('gift', [1.4, 2.35, 2.3], scale=.8, yaw=12)])
shot(37, 38, 'bedroom', {'sam': A('thinking', at=[1.4, 0, .2], do=[X('shock', 'ticking'), {'eyes': 'down', 'at': 0}])}, RAW([2.0, 2.6, 9.6], [1.4, 2.7, 1.2], [1.8, 2.5, 7.8], f=44, S=6), [ST('clock', 'ticking', [.8, .17], .22, sfx=False)] + [SF('tick', f'was{d}', 1.3) for d in ('', '+0.25', '+0.5', '+0.75')], mood='night', setOpts=BED, props=[PR('gift', [1.4, 0, 2.6], scale=1.15, tick='was')])
GS = [0, .3, 4.9]
shot(39, 40, 'suburb', {'sam': A('determined', at=[0, .5, -3.6], hold={'type': 'gift', 'scale': .8}, do=[D('run', 0, 1.05, to=[0, .3, 3.2], face='front')])}, C([0, 2.9, 1.5], 'full', **{'from': 'front-left'}), [], xmas=DARK)
shot(41, 42, 'suburb', {'sam': A('strain', at=[0, .3, 3.0], do=[D('kneel', 0, 3, hold=True), X('surprised', 'open')])}, C('sam', 'cowboy', look=[0, -.4, 0]), [SF('swish', 'ripped', .8), SF('sparkle', 'open', .7)], xmas=DARK, props=[PR('gift', GS, scale=1.0, open='ripped')])
IN = lambda *p: [PR('gift', [0, .3, 4.4], scale=1.5, open=-2)] + list(p)
INS = RAW([.7, 5.0, 11.2], [0, 2.95, 4.4], [.5, 4.6, 9.8], f=40, S=5)
shot(43, 44, 'suburb', None, INS, [SF('tick', 'countdown', 1.2), SF('tick', 'countdown+0.4', 1.2)], xmas=DARK, props=IN(PR('countdown', [0, 3.5, 4.4], start=10, at0='countdown', bob=.06, scale=.72)))
shot(45, 45, 'suburb', None, INS, [SF('ding', 'light', .5)], xmas=DARK, props=IN(PR('tinylight', [0, 2.7, 4.4], scale=1.4, on=False, bob=.06)))
shot(46, 46, 'suburb', None, INS, [SF('swish_soft', 0, .8)], xmas=DARK, props=IN(PR('note', [0, 3.75, 4.5], text='For Sam', bob=.06, scale=.66)))
shot(47, 48, 'suburb', None, RAW([.2, 3.9, 13.2], [0, 3.2, 4.5], [.1, 3.7, 12.3], f=44, S=6), [SF('silent_b', 0, .85)], xmas=DARK, props=[PR('note', [0, 3.7, 4.5], text="Erased isn't\ngone, Sam.", bob=.05)])
shot(49, 49, 'suburb', {'sam': A('surprised', at=[0, .3, 3.4], do=[X('worried', 'Sam')])}, C('sam', 'close'), [], xmas=DARK)
shot(50, 51, 'suburb', {'dadghost': A('smile', at=[0, .3, 3.4], talk=True, do=[D('nod', 'turn', 1)])}, C('dadghost', 'cowboy', **{'from': 'front-left'}), [], xmas=DARK, tint='#6a8cff')
shot(52, 53, 'suburb', {'sam': A('sad', at=[0, .3, 3.4], do=[X('cry', 'Dad')])}, C('sam', 'close', **{'from': 'front-right'}), [ST('heart', 'Love', [.8, .16], .2, sfx='pop_small')], xmas=DARK)
# ---------------------------------------------------------------- the eraser
shot(54, 55, 'suburb', {'sam': A('sad', at=[0, .3, 4.2], face='back')}, RAW([2.4, 3.2, 13], [0, 9, -12], [2.0, 3.0, 11.6], [0, 11, -14], f=60, S=26), [SF('servo', 'giant-0.3', 1), {'shake': .1, 'at': 'giant', 'gain': .5}], xmas=DARK, props=[ER([[0, -75, .1], ['giant', -30, .8]])])
shot(56, 57, 'suburb', None, RAW([3, 15, 14], [0, 22.5, -20], [.6, 15, 6], [0, 22.8, -20], f=46, S=22), [SF('riser', 0, .7)], xmas=DARK, tint='#ff5a5a', props=[ER([[0, -40, .1], ['turned', 0, .55]], pitch=14)])
MY = [3.2, 0, 8]
shot(58, 59, 'suburb', {'mayor': A('furious', at=MY, talk=True, do=[D('point', 0, 2, hold=True)])}, C('mayor', 'close', angle='low', dutch=6), [{'punch': .1, 'at': 'light'}], xmas=DARK)
shot(60, 61, 'suburb', {'mayor': A('furious', at=MY, do=[D('panic', 'screamed', 1)]), 'cop1': A('angry', at=[.6, 0, 7], do=[D('point', 0, 2, hold=True)]), 'cop2': A('angry', at=[5.8, 0, 7], do=[D('point', 0, 2, hold=True)])}, RAW([3.2, 2.6, 19.4], [3.2, 3.7, 7.5], [3.2, 2.6, 18], f=46, S=10), [{'icon': 'anger', 'on': 'mayor', 'at': 'screamed'}], xmas=DARK)
shot(62, 62, 'suburb', None, RAW([.4, 3.7, 9.4], [0, 3.2, 4.4], [.2, 3.5, 7.8], f=40, S=5), [SF('tick', 'Three', 1.4)], xmas=DARK, props=[PR('countdown', [0, 3.2, 4.4], text='0:03', scale=.5)])
shot(63, 63, 'suburb', {'sam': A('scared', at=[0, .3, 4.2], hold=LIGHT(on=False), do=[D('tremble', 0, 2)])}, C('sam', 'full', angle='high', look=[0, .8, 0]), [POP('2', 'Two', '#ff4d4d', (.5, .15), .3), SF('tick', 'Two', 1.2), SF('erase', .2, .5)], xmas=DARK, props=[PR('eraserblock', [-7.2, 0, 2.6], move={'to': [-4.8, 0, 2.6], 'at': 0, 'dur': .8})])
shot(64, 64, 'suburb', {'sam': A('determined', at=[0, .3, 4.2])}, C('sam', 'extreme'), [POP('1', 'One', '#ff4d4d', (.5, .15), .3), SF('tick', 'One', 1.2)], xmas=DARK)
shot(65, 65, 'suburb', {}, RAW([.5, 3.0, 8.4], [0, 2.7, 4.4], [.4, 2.9, 7.6], f=40, S=4), [SF('click', 'Click', 1.2)], xmas=DARK, props=[PR('tinylight', [0, 2.0, 4.4], scale=1.15, on='Click', light=6, em=1.0)])
shot(66, 67, 'suburb', {'sam': A('scared', at=[0, .3, 4.2], hold=LIGHT(light=8), do=[X('asleep', 'closed'), D('hold', 0, 3)])}, C('sam', 'medium', look=[0, .2, 0]), [], xmas=DARK, props=[PR('eraserblock', [-6.5, 0, 1.4], move={'to': [-3.4, 0, 1.4], 'at': 0, 'dur': 1.1})])
# ---------------------------------------------------------------- the lights
NEXT = 4
shot(68, 68, 'suburb', {'sam': A('asleep', at=[13.0, .3, 4.6], hold=LIGHT(light=6))}, RAW([17.4, 3.6, 19.5], [14.6, 5.6, -4], [17.2, 3.6, 18.6], f=58, S=16), [SF('click', 'Click', 1.2)], xmas={'on': {str(NEXT): 'Click+0.14'}})
shot(69, 70, 'suburb', {'sam': A('surprised', at=[13.0, .3, 4.6], face=0, do=[X('happy', 'lit')], hold=LIGHT(light=6))}, RAW([16.4, 3.0, 15.2], [14.2, 5.4, -3], [16.0, 3.0, 13.8], f=60, S=16), [SF('sleigh', 'lit', .6)], xmas={'on': {str(NEXT): 0}})
shot(71, 72, 'school', None, RAW([5, 3, 27], [0, 8, -10], [3.4, 3, 22], f=58, S=26), [SF('click', 'Click', 1.2), SF('sleigh', 'school', .5)], xmas={'on': {'0': 'Click+0.14'}})
shot(73, 75, 'suburb', None, RAW([-3, 7, 20], [-1, 6.4, -11], [0, 14, 25], [0, 4.5, -11], f=70, f1=96, S=34), [SF('click', 'Click', 1.2)] + [SF('click', f'whole+{d:.2f}', .4) for d in (0, .14, .28, .42, .56, .7)] + [SF('sparkle', 'street', .7)], xmas={'all': 'Click+0.14', 'stagger': .12, 'order': [3, 2, 4, 1, 5, 9, 8, 10, 0, 6, 7, 11]})
KIDS = ['kid', 'girl', 'grandma', 'boy', 'worker']
def folk(expr='happy', z=4.4, **k): return {n: A(expr, at=[(i - 2) * 2.7, .3 if z < 5 else 0, z + (i % 2) * .7], hold=LIGHT(light=4 if i == 2 else None, up=True, color=['#ffcf3a', '#ff5a5a', '#5aff8a', '#5ab4ff', '#ff7ad8'][i]), do=[D('hold', 0, 4, up=True)], **k) for i, n in enumerate(KIDS)}
shot(76, 76, 'suburb', folk(), C(['girl', 'boy'], 'full', look=[0, .6, 0]), [SF('cheer', 'Everyone', .35)], xmas={'all': 0})
shot(77, 78, 'bedroom', {'girl': A('happy', at=[1.6, 0, -.6], face=5, do=[D('cheer', 0, 2, sfx=False)])}, RAW([2.6, 3.2, 11.4], [.5, 3.2, -1.2], [2.3, 3.0, 10.2], f=48, S=8), [{'sparkle': [-.7, 1.6, .6], 'at': 'present'}], mood='night', setOpts={'raised': True, 'wall': '#f2c4dc', 'blanket': '#ff7eb6'}, props=[PR('gift', [-.7, 0, .6], scale=1.05, color='#25a05a', open='found', yaw=15)])
shot(79, 80, 'suburb', None, RAW([-6, 14, 12], [0, 22.6, -20], [-4, 14, 8], f=48, S=22), [SF('servo', 'could', .7)], xmas={'all': 0}, props=[ER([[0, 0, .1], ['eraser', -35, .4], ['could', 30, .5]], pitch=14)])
shot(81, 82, 'suburb', folk('grin'), C(['kid', 'worker'], 'full', angle='high', fov=60), [POP('1 AT A TIME', 'one', size=.12)], xmas={'all': 0})
EY = dict(xmas={'all': 0})
shot(83, 83, 'suburb', {'mayor': A('surprised', at=[0, 0, 9], face='back', do=[D('panic', 0, 1)])}, RAW([1, 4.5, 21], [0, 12, -14], [1, 4.3, 20], f=62, S=30), [ST('arrow', 'left', [.2, .2], .2, dir=0), SF('servo', 0, .8)], props=[ER([[0, 10, .1], ['left-0.25', -85, .5]], beam=True)], **EY)
shot(84, 84, 'suburb', {'mayor': A('shock', at=[0, 0, 9], face='back', do=[D('panic', 0, 1)])}, RAW([-1, 4.5, 21], [0, 12, -14], [-1, 4.3, 20], f=62, S=30), [ST('arrow', 'right', [.8, .2], .2, dir=180), SF('servo', 0, .8)], props=[ER([[0, -85, .1], ['right-0.3', 85, .5]], beam=True)], **EY)
shot(85, 86, 'suburb', None, RAW([4, 14, 14], [0, 23.4, -20], [2.6, 14, 10], f=50, S=22), [SF('steam', 'started', .9), ST('warning', 'smoking', [.5, .15], .22), {'shake': .07, 'at': 'started', 'dur': 1.2}], props=[ER([[0, 60, .1], [.1, -50, .4], [.5, 50, .4], [.9, -20, .4]], smoke='started', pitch=14)], **EY)
shot(87, 87, 'suburb', {'mayor': A('terrified', at=[-2.6, 0, 9.5], face='back', do=[D('scared', 0, 1)]), 'sam': A('happy', at=[2.4, 0, 9.5], face='back', do=[D('cheer', 'Boom', 1, sfx=False)])}, RAW([1, 4, 22], [0, 13, -14], [1, 4.4, 23.5], f=64, S=30), [SF('explosion', 'Boom', 1.0), {'flash': True, 'at': 'Boom', 'sfx': False, 'color': '#ffd890'}, {'shake': .35, 'at': 'Boom', 'dur': .7, 'sfx': False}], props=[ER([[0, 0, .1]], smoke=-1, boom='Boom')], **EY)
# ---------------------------------------------------------------- everyone comes home
shot(88, 90, 'suburb', {'sam': A('surprised', at=[0, 0, 13], do=[X('worried', 'snow')])}, C('sam', 'medium', **{'from': 'front-left'}), [SF('silent_c', .2, .9)], **EY)
def walkers(z0, z1, dur): return {n: A('happy', at=[x, 0, z0 - dz], do=[D('walk', 0, dur, to=[x * .9, 0, z1 - dz], face='front')], **({'scale': .75} if n == 'baby' else {})) for n, x, dz in [('neighbor', -3.4, 0), ('mia', .2, 1.8), ('grandpa', 3.4, .4), ('baby', -1.6, 3.2), ('chef', 2.0, 4.2), ('nurse', -4.6, 5)]}
shot(91, 93, 'suburb', walkers(3.5, 8.6, 2.2), RAW([1.4, 2.8, 25.5], [0, 3.8, 6], [1.0, 2.8, 24.5], f=54, S=16), [], **EY)
shot(94, 95, 'suburb', {'dad': A('smile', at=[0, 0, 6.5], do=[D('walk', 0, .95, to=[0, 0, 9.5], face='front'), X('happy', 'Dad')])}, RAW([.8, 2.0, 18.5], [0, 3.6, 8.5], [.5, 2.0, 16], [0, 4.0, 9.5], f=48, S=9), [ST('heart', 'Dad', [.8, .17], .2, sfx='sparkle')], **EY)
DP = [0, 0, 9.5]
shot(96, 98, 'suburb', {'dad': A('smile', at=DP, talk=['start', 'late+0.5'], do=[D('shrug', 'late', .8), X('embarrassed', 'late')])}, C('dad', 'close', **{'from': 'front-right'}), [], **EY)
shot(99, 100, 'suburb', {'sam': A('cry', at=[2.6, 0, 9.5], face=-90, do=[D('run', .1, .5, to=[1.25, 0, 9.5], face=-90), D('hug', .55, 3), X('happy', 'had')], scale=.86), 'dad': A('happy', at=[-.5, 0, 9.5], face=70, talk=True, do=[D('hug', .4, 3)])}, C([.4, 3.4, 9.5], 'full', fov=40), [], **EY)
shot(101, 102, 'suburb', {'dad': A('grin', at=[-1.4, 0, 9.5], talk=True, do=[D('wave', 'presents', 1)]), 'sam': A('laugh', at=[1.5, 0, 9.7], scale=.86)}, C(['dad', 'sam'], 'full'), [SF('sleigh', 'presents', .6)], props=[PR('gift', [-2.6, 0, 11.4], color='#25a05a'), PR('gift', [-1.0, 0, 11.9], color='#2f7bf0', scale=.8, yaw=10), PR('gift', [-2.4, 1.3, 11.3], color='#e0202a', scale=.75, yaw=25), PR('gift', [2.4, 0, 11.4], color='#ffd21f', ribbon='#e0202a', scale=1.05), PR('gift', [.7, 0, 12.1], color='#b05ae0', scale=.75, yaw=-20), PR('gift', [2.5, 1.35, 11.4], color='#ff7eb6', scale=.72, yaw=15)], **EY)
shot(103, 104, 'suburb', None, RAW([-4, 21, 25], [0, 3, -5], [-1, 16.5, 25], f=62, S=34), [], props=[PR('xtree', [0, 0, 9], scale=1.35)], **EY)
shot(105, 106, 'suburb', {'elf1': A('angry', at=[-2.4, .3, 3.8], do=[D('armscross', 0, 3, hold=True)]), 'elf2': A('angry', at=[2.4, .3, 3.8], do=[D('armscross', 0, 3, hold=True)])}, C(['elf1', 'elf2'], 'full', look=[0, .8, 0]), [ST('no', 'illegal', [.5, .15], .26, slam=True, gain=.5)], props=[PR('xtree', [0, 0, -1])], **EY)
shot(107, 108, 'suburb', {'mayor': A('nervous', at=[0, .3, 3.4], hold=LIGHT(color='#ff5a5a', light=3), do=[X('shock', 'down+0.35'), {'eyes': 'left', 'at': 'down+0.5'}]), 'elf1': A('furious', at=[-6.5, .3, 3.0], do=[D('run', 'down+0.15', .45, to=[-2.5, .3, 3.2], face=60), D('grab', 'down+0.6', 2)]), 'elf2': A('furious', at=[6.5, .3, 3.0], do=[D('run', 'down+0.15', .45, to=[2.5, .3, 3.2], face=-60), D('grab', 'down+0.6', 2, arm='L')])}, C('mayor', 'full', look=[0, .5, 0], amount=.12), [{'stamp': {'text': 'ILLEGAL', 'y': .17}, 'at': 'down+0.7', 'gain': .5}], out='fade', **EY)
SANTA = {'hat': 'santa', 'hatColor': '#e0202a'}
story = {
  'title': 'In This Town, Christmas Is Banned', 'fps': 30, 'width': 720, 'height': 1280, 'tail': 1.7,
  'style': {'caption': {'preset': 'bold'}, 'nightLook': 'snownight'},
  'cast': {
    'sam': {'preset': 'hero', 'scarf': '#e0202a'}, 'mom': {'preset': 'mom', 'skin': '#e0ab82'}, 'dad': {'preset': 'dad', 'top': 'sweater', 'shirt': '#2f8a4a', 'scarf': '#e0202a'}, 'dadghost': {'preset': 'dad', 'top': 'sweater', 'shirt': '#2f8a4a', 'scarf': '#e0202a', 'ghost': True},
    'neighbor': {'skin': '#c58c5c', 'top': 'sweater', 'shirt': '#e0202a', 'pants': '#2b3a55', 'hair': 'short', 'hairColor': '#1b120c', **SANTA},
    'santa': {'skin': '#f1c0a0', 'top': 'tee', 'shirt': '#e0202a', 'shirtDesign': 'belt', 'pants': '#c81a24', 'shoes': '#151518', 'santabeard': True, **SANTA},
    'cop1': {'preset': 'guard', 'shirtDesign': 'guard:NO XMAS'}, 'cop2': {'preset': 'guard', 'shirtDesign': 'guard:NO XMAS', 'skin': '#e9b98f'},
    'elf1': {'preset': 'guard', 'shirtDesign': 'guard:XMAS', **SANTA}, 'elf2': {'preset': 'guard', 'shirtDesign': 'guard:XMAS', 'skin': '#e9b98f', **SANTA},
    'mayor': {'preset': 'mayor', 'skin': '#e9b98f', 'shirt': '#3a3f4c', 'accent': '#c81a24', 'pants': '#23262f', 'bandColor': '#c81a24'},
    'girl': {'preset': 'girl', 'skin': '#e8b892', 'scarf': '#ffffff'}, 'kid': {'preset': 'kid', 'scarf': '#ffd21f'}, 'boy': {'preset': 'boy', 'scarf': '#2f9bff'}, 'grandma': {'preset': 'grandma', 'skin': '#d9a47c', 'hairColor': '#b9b9c2', 'scarf': '#e0202a'},
    'worker': {'preset': 'worker', 'sleeves': 'long', **SANTA}, 'mia': {'preset': 'sister', 'skin': '#a5714a', 'scarf': '#ffffff'}, 'baby': {'preset': 'bestfriend'}},
  'music': [{'at': 'c0', 'mood': 'mystery'}, {'at': 'c16', 'mood': 'funny'}, {'at': 'c23', 'mood': 'calm', 'gain': .5}, {'at': 'c30', 'mood': 'mystery'}, {'at': 'c37', 'mood': 'tension'}, {'at': 'c47', 'mood': 'calm', 'gain': 0}, {'at': 'c54', 'mood': 'chase'}, {'at': 'c65', 'mood': 'calm', 'gain': 0}, {'at': 'c68', 'mood': 'wonder'}, {'at': 'c79', 'mood': 'chase'}, {'at': 'c87', 'mood': 'calm', 'gain': 0}, {'at': 'c101', 'mood': 'happy'}],
  'shots': shots}
for s in shots:
    if s.get('xmas', {}).get('all') is not None or s.get('xmas', {}).get('on'): s['look'] = 'snownight' if s['c'] == [73, 75] else 'xmasnight'
    for f in s.get('fx', []): f.pop('tint', None)
    if 'fx' in s: s['fx'] = [f for f in s['fx'] if set(f) - {'at'}]
json.dump(story, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'story.json'), 'w'), indent=1)
print(len(shots), 'shots')
