"""Writes story.json for "One neighbor is fake". Sam (cast sam, samd, samc) never blinks, has no shadow and is in every shot."""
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


SAM = {'preset': 'hero', 'blink': False, 'noshadow': True}
SAMD = {**SAM, 'hat': 'fedora', 'hatColor': '#8a5a34'}
MIA = {'preset': 'sister'}
GARY = {'skin': '#f1c9a5', 'top': 'plaid', 'shirt': '#2f9e57', 'pants': '#6b4a2e', 'hair': 'short', 'hairColor': '#d9661f', 'extras': ['stache']}
MAYOR = {'preset': 'mayor', 'skin': '#f1c9a5', 'hair': 'bald', 'hat': 'top', 'hatColor': '#141418', 'oldman': True, 'extras': [], 'shirt': '#6a2fb0', 'accent': '#ffd21f', 'chain': True}
MAIL = {'skin': '#8a5a36', 'top': 'uniform', 'shirt': '#2f5fbf', 'pants': '#26365e', 'hat': 'cap', 'hatColor': '#2f5fbf', 'satchel': True, 'hair': 'short', 'hairColor': '#1b1410'}
GRAN = {'preset': 'grandma'}
BAKER = {'preset': 'chef'}
TICK = lambda ref, n, gap, g=.9: [SF('tick', f'{ref}+{.02 + i * gap:.2f}', g) for i in range(n)]
SO = {'nofountain': True}
# --------------------------------------------------------------- hook: a house is already being deleted, everybody suspects everybody
HS = {'sam': lambda e, do=None, **k: A(e, at=[-2.9, 0, 9.2], face=4, do=do, **k), 'gary': lambda e, do=None: A(e, at=[2.9, 0, 9.0], face=-4, do=do), 'mia': lambda e, do=None: A(e, at=[0, 0, 9.8], face=0, scale=.78, do=do)}
HCAM = RAW([0, 3.6, 24.5], [0, 6.4, 0], [0, 3.7, 23.4], [0, 6.3, 0], f=56, S=17)
HCR = lambda e, do=None: {'n': 12, 'rows': 2, 'center': [0, 0, 5.2], 'yaw': 0, 'spacing': 2.7, 'expr': e, **({'do': do} if do else {})}
PT = lambda d, at: D('point', at, 3, dir=d)
shot(0, 2, 'suburb', {'sam': HS['sam']('shock', [X('sus', 'fake-.1'), PT('left', 'fake-.1') | {'arm': 'L', 'fade': .08}]), 'gary': HS['gary']('shock', [X('sus', 'fake-.1'), PT('right', 'fake-.1') | {'fade': .08}]), 'mia': HS['mia']('shock', [X('surprised', 'one'), D('shrug', 'fake-.1', 2)])}, HCAM,
     [SF('glitch_a', 0, .55), SF('gasp_hit', 0, .7), SF('boom_low', 0, .7), SH(.1, 0, .3), SF('whoosh', 'fake-.16', .8), SF('clap_2', 'fake-.02', .9), SF('night_hit', 'fake', .45), {'punch': .05, 'at': 'fake', 'dur': .3, 'sfx': False}], del_={'3': [[0, 1.35, 2.6]]}, p0={'3': .32}, dof=0, crowd=HCR('shock', [D(None, 'fake-.1', 4, expr='sus'), PT('side', 'fake-.04')]))
FL = lambda g=1.1: [{'flash': True, 'at': 0, 'sfx': False}, SF('camera', 0, g)]
shot(3, 3, 'suburb', {'gary': A('nervous', at=[.5, .3, 3.6]), 'sam': A('grin', at=[-2.1, .3, 1.4], face=14)}, RAW([.2, 4.1, 12.2], [-.2, 4.2, 3], [.1, 4.1, 11.6], f=42, S=6), FL())
MSHOT = dict(cast={'mail': A('surprised', at=[-.6, 0, 7]), 'sam': A('smile', at=[2.0, 0, 4.6], face=-12)}, cam=RAW([-.2, 4.0, 15.6], [.3, 4.1, 6], [-.1, 4.0, 14.9], f=42, S=6))
shot(4, 4, 'plaza', MSHOT['cast'], MSHOT['cam'], FL())
shot(5, 5, 'park', {'gran': A('happy', at=[.9, 0, 6]), 'sam': A('surprised', at=[-1.9, 0, 3.6], face=14)}, RAW([.2, 3.8, 14.8], [-.2, 4.0, 5], [.1, 3.8, 13.8], f=42, S=6), FL())
TWR = PR('clocktower', [0, 0, -9])
shot(6, 7, 'park', {'sam': A('worried', at=[-1.6, 0, 6.5], face=170, do=[D('look', 0, 3, down=-.4)]), 'mia': A('worried', at=[1.5, 0, 6.7], face=190, scale=.78)}, RAW([1.0, 2.2, 17.5], [0, 9.5, -8], [.5, 2.2, 15.8], f=62, S=18), [*TICK('if', 6, .22, 1.3), SF('bell_tower', 'midnight', .5)], mood='night', props=[TWR])
shot(8, 9, 'suburb', {'sam': A('terrified', at=[-1.6, 0, 9], do=[D('panic', 0, 3)]), 'gary': A('terrified', at=[2.4, 0, 8], do=[{'do': 'run', 'at': 0, 'to': [14, 0, 8], 'dur': 1.9}]), 'gran': A('terrified', at=[-5, 0, 7], do=[{'do': 'run', 'at': 0, 'to': [-15, 0, 7], 'dur': 1.9}])}, RAW([2, 7.5, 33], [0, 5.4, -4], [1, 7.0, 30], f=58, S=28), [SF('glitch_b', 0, .5), SF('rubble_fall', 'town', .4), SF('glitch_a', 'deleted', .6), SF('boom_low', 'deleted', .5)], dof=0,
     del_={'2': [[0, 1.35, 1.7]], '3': [['town', 1.35, 1.3]], '4': [[.3, 1.35, 1.6]], '1': [['gets', 1.35, 1.2]], '5': [['town', 1.35, 1.2]]})
# --------------------------------------------------------------- the clues (fair play: Sam breaks both rules in front of everybody)
shot(10, 10, 'suburb', {'sam': A('calm', at=[0, .3, 3.6], do=[POSE(aR=[-1.42, 0, .3], at=0)])}, RAW([-.5, 4.5, 11.8], [-.2, 4.5, 3.6], [-.4, 4.6, 10.4], f=40, S=4), [SF('swish', 0, .5), SF('glass_clink', .12, .3), SF('heartbeats', .05, .55)], props=[PR('magnifier', [-.62, 4.72, 6.1], eye=True, scale=.92)])
BL = lambda: [X('asleep', 'blink-.02'), X('calm', 'blink+.17')]
shot(11, 12, 'suburb', {'mia': A('calm', at=[-1.0, 0, 6.6], face=4, scale=.72, do=BL(), blink=False), 'gary': A('calm', at=[-2.1, .3, 3.4], face=6, do=BL(), blink=False), 'mail': A('calm', at=[0, .3, 3.0], face=0, do=BL(), blink=False), 'sam': A('calm', at=[2.1, .3, 3.5], face=-6)}, RAW([0, 4.3, 17.2], [0, 4.3, 3.6], [0, 4.3, 15.6], f=45, S=7), [SF('pop_small', 'blink', 1.6), SF('pop_small', 'blink+.04', 1.4), SF('pop_small', 'blink+.19', 1.2)])
shot(13, 14, 'suburb', {'gary': A('calm', at=[-3.4, 0, 6], do=[{'do': 'walk', 'at': -1, 'to': [-1.4, 0, 9], 'dur': 3}]), 'gran': A('calm', at=[0, 0, 4.0], do=[{'do': 'walk', 'at': -1, 'to': [1.4, 0, 7], 'dur': 3}]), 'sam': A('calm', at=[3.2, 0, 7], do=[{'do': 'walk', 'at': -1, 'to': [4.2, 0, 10.4], 'dur': 3}]), 'mail': A('calm', at=[-5.4, 0, 2], do=[{'do': 'walk', 'at': -1, 'to': [-4.2, 0, 5], 'dur': 3}])}, RAW([0, 14, 25], [.2, .8, 8.2], [.2, 12.5, 23.6], f=46, S=14), [SF('step', .1, .8), SF('step', .45, .8), SF('step', .8, .8), SF('night_hit', 'shadow', .4)], sunDir=[-5, 15, -12])
# --------------------------------------------------------------- suspects
KIT = dict(cast={'gary': A('grin', at=[-1, 0, -1.5], hold={'type': 'fork'}, do=[D('eat', 0, 9)]), 'samd': A('sus', at=[2.3, 0, -.6], face=-50, do=[D('look', 0, 9, down=.15)], hold={'type': 'magnifier', 'scale': .5})}, cam=RAW([-.2, 5.0, 9.4], [.3, 3.9, -1], [0, 4.9, 8.3], f=46, S=8))
shot(15, 17, 'kitchen', KIT['cast'], KIT['cam'], [SF('fork_clink', 'gary', 1.1), SF('slurp', 'soup', 1.3), SF('fork_clink', 'fork', 1.2), SF('slurp', 'fork+.3', 1.2, .9)], props=[PR('soupbowl', [-.7, 2.62, 2.0], scale=.9)])
shot(18, 18, 'kitchen', {'samd': A('sus', at=[1.4, 0, -.2], face=0, eyes='left'), 'gary': A('grin', at=[-1.2, 0, -2.6], hold={'type': 'fork'}, do=[D('eat', 0, 9)])}, RAW([1.1, 4.7, 6.6], [1.0, 4.7, -.2], [1.15, 4.8, 4.9], f=42, S=3.5), [SF('night_hit', .02, .55), SF('boop', .55, .5)], music=None)
DOG = lambda at, **k: PR('dog', at, **k)
shot(19, 20, 'suburb', {'mail': A('talk', at=[-1.5, 0, 8.6], face=62, do=[D('bow', 'barks-.12', 1.2), X('shock', 'barks-.05')]), 'samd': A('sus', at=[4.6, .3, 3.4], face=-35)}, RAW([.8, 3.2, 20], [.6, 3.2, 7], [.7, 3.1, 18.4], f=46, S=9), [SF('dogs_bark', 'barks', .8, 1.0), {'icon': 'question', 'pos': [.67, .36], 'at': 'dogs', 'dur': .8}, SF('boop', 'dogs', .4)], props=[DOG([2.1, 0, 8.8], yaw=-70, scale=1.25)])
shot(21, 21, 'suburb', {'samd': A('sus', at=[-.9, 0, 8.4], eyes='right'), 'mail': A('grin', at=[3.6, 0, 3.8], face=-20, do=[D('wave', 0, 3)])}, RAW([.3, 3.0, 16.6], [.4, 3.4, 8], [.2, 3.2, 14.2], f=46, S=7), [SF('night_hit', .02, .55), SF('dogs_bark', .72, .35, 1.25)], props=[DOG([1.5, 0, 8.8], scale=1.3)])
shot(22, 24, 'plaza', {'gran': A('smile', at=[.4, 0, 7], hold={'type': 'paper', 'text': 'FINE!', 'scale': 1.25}, do=[X('grin', 'smiled')]), 'cop': A('confused', at=[3.0, 0, 5.4], face=-25), 'samd': A('sus', at=[-2.6, 0, 5.2], face=25)}, RAW([.2, 3.6, 17.2], [.2, 3.9, 6], [.3, 3.7, 15.4], f=44, S=8), [SF('paper', 'grandma', .7), SF('sparkle', 'smiled', .5)])
shot(25, 25, 'plaza', {'gran': A('smile', at=[.4, 0, 7], hold={'type': 'paper', 'text': 'FINE!', 'scale': 1.25}), 'cop': A('surprised', at=[3.6, 0, 5.0], face=-25), 'samd': A('determined', at=[-2.9, 0, 6.4], face=50, do=[D('point', 0, 2)])}, RAW([0, 3.8, 18.4], [0, 4.2, 6], [0, 3.9, 17.4], f=44, S=9), [SF('whoosh', 0, .6), SF('impact', 'arrest+.14', .55), SF('cuffs', 'arrest+.2', 1.2), SH(.16, 'arrest+.14')], props=[PR('cage', [.4, 0, 7], drop='arrest+.14', scale=1.06)])
# --------------------------------------------------------------- Sam and Mia
shot(26, 28, 'suburb', {'samd': A('smirk', spot='sidewalk', do=[D('handsonhips', 0, 3)])}, C('samd', 'medium', 'push', side=6, angle='low'), [SF('pop', 0, .5), ST('star', 'detective', [.74, .3], .2), SF('ding', 'detective', .6)])
shot(29, 30, 'suburb', {'samd': A('nervous', spot='sidewalk', eyes='left')}, C('samd', 'close', 'static', side=-4), [SF('boing', .1, .5)])
ART = [PR('chalkart', [-2.6, .0, 9.6], kind='sun'), PR('chalkart', [3.0, .0, 9.8], kind='flower'), PR('chalkart', [-3.1, .0, 6.9], kind='heart', size=1.9), PR('chalkart', [4.5, 0, 7.2], kind='brother', size=2.6)]
shot(31, 33, 'suburb', {'mia': A('grin', at=[.9, 0, 8], scale=.78, do=[D('wave', 'mia', 1.2)]), 'samd': A('smile', at=[-1.6, 0, 7.2], face=12)}, RAW([.4, 3.4, 17.8], [-.2, 3.7, 7], [.3, 3.4, 16.2], f=44, S=8), [SF('pop', 'mia', .6), SF('giggle', 'assistant', .5)], props=ART)
shot(34, 36, 'suburb', {'mia': A('grin', at=[.6, 0, 7.6], face=-12, scale=.78, hold={'type': 'chalk'}, do=[D('kneel', 0, 9), D('look', 0, 9, down=.35)]), 'samd': A('smile', at=[-2.6, 0, 5.6], face=20)}, RAW([1.4, 7.0, 17.2], [0, 1.7, 8.4], [1.0, 6.6, 15.8], f=46, S=8), [SF('chalk1', 0, .8), SF('chalk2', 'draws', 1.2), SF('chalk1', 'chalk', 1.1)], props=[*ART[:2], PR('chalkart', [.4, 0, 10.4], kind='dog', size=3.0, t0=0, t1='chalk+.3')])
# --------------------------------------------------------------- the investigation
shot(37, 38, 'plaza', {'samd': A('sus', at=[-5, 0, 8.6], hold={'type': 'magnifier', 'scale': .5}, do=[{'do': 'walk', 'at': -.3, 'to': [4, 0, 8.6], 'dur': 1.6}])}, RAW([-1.5, 3.6, 21], [-1, 4.2, 5], [1.5, 3.6, 20], [1, 4.2, 5], f=46, S=11), [SF('step', i * .24, .8) for i in range(5)], crowd={'n': 9, 'rows': 1, 'center': [0, 0, 5], 'yaw': 0, 'spacing': 2.5, 'expr': 'nervous'})
CHK = lambda at, pos: [ST('check', at, pos, .22), SF('ding', at, .6)]
shot(39, 41, 'downtown', {'baker': A('surprised', spot='sidewalk', stretch=['poked', 'poked+.28'], do=[X('shock', 'poked'), X('grin', 'real')]), 'samd': A('thinking', at=[-2.5, .3, 5.6], face=62, do=[POSE(aR=[-1.55, 0, -.1], at='poked-.12', dur=.5, fade=.07)])}, C(['baker', 'samd'], 'cowboy', 'push', amount=.3), [SF('squeak', 'poked', 1.0), SF('boing', 'poked+.25', .5), *CHK('real', [.72, .2])])
shot(42, 44, 'plaza', {'mayor': A('surprised', at=[.8, 0, 7], do=[X('laugh', 'tickled'), D('laugh', 'tickled', 4), D('tremble', 'tickled', 4)]), 'samd': A('grin', at=[-1.5, 0, 7.5], face=70, do=[D('type', 'tickled-.1', 1.3)])}, RAW([.2, 3.9, 17.6], [0, 4.4, 7], [0, 4.0, 15.9], f=44, S=8), [SF('laugh_toon', 'tickled', .8), SF('laugh_toon', 'very-.05', .45, 1.08), *CHK('very', [.76, .17])])
shot(45, 47, 'plaza', {'samd': A('determined', at=[-2.4, 0, 1], do=[{'do': 'walk', 'at': -.5, 'to': [-1.7, 0, 8], 'dur': 3.6}]), 'mia': A('determined', at=[1.4, 0, 1.2], scale=.78, do=[{'do': 'walk', 'at': -.5, 'to': [1.3, 0, 8.2], 'dur': 3.6}])}, RAW([.6, 5.6, 22], [0, 2.8, 3], [.3, 4.6, 20], f=46, S=12), [SF('step', .1 + i * .36, .9) for i in range(6)] + [SF('riser', 'suspect', .35)], mood='sunset')
shot(48, 48, 'suburb', {'gary': A('sus', at=[0, .3, 2.6], hold={'type': 'fork', 'dry': True}, blink=False), 'samd': A('sus', at=[-2.0, 0, 7.6], face=165)}, RAW([-.6, 4.3, 13.8], [.1, 4.4, 2.6], [-.2, 4.3, 11.2], f=38, S=5), [SF('night_hit', 0, .8), SF('fork_clink', .2, .8)], mood='sunset')
DUEL = lambda ga, sa, **k: {'samd': A(sa, at=[-1.35, 0, 7.5], face=90, **k), 'gary': A(ga, at=[1.35, 0, 7.5], face=-90, blink=False)}
shot(49, 50, 'suburb', {'samd': A('angry', at=[-1.35, 0, 7.5], face=78, do=[X('shock', 'blink'), X('determined', 'yelled'), D('point', 'blink', .8)]), 'gary': A('shock', at=[1.35, 0, 7.5], face=-78, blink=False, do=[D('flinch', 'blink', .5), X('sus', 'yelled')])}, RAW([0, 4.3, 17.2], [0, 4.4, 7.5], [0, 4.4, 15.0], f=40, S=7), [SF('gasp_hit', 'blink', .5), SH(.1, 'blink', .25)], mood='sunset')
shot(51, 51, 'suburb', {'gary': A('determined', at=[.5, 0, 7.0], face=-14, blink=False), 'samd': A('determined', at=[-1.45, 0, 9.8], face=150)}, RAW([-.2, 4.9, 16.6], [.05, 4.6, 7.5], [-.1, 4.9, 15.4], f=36, S=4), [SF('tick', .1, 1.1), SF('tick', .45, 1.1)], mood='sunset')
shot(52, 52, 'suburb', {'samd': A('determined', at=[-.5, 0, 7.0], face=14), 'gary': A('determined', at=[1.45, 0, 9.8], face=-150, blink=False)}, RAW([.2, 4.9, 16.6], [-.05, 4.6, 7.5], [.1, 4.9, 15.4], f=36, S=4), [SF('tick', .1, 1.1), SF('tick', .45, 1.1)], mood='sunset')
shot(53, 54, 'suburb', DUEL('determined', 'determined'), RAW([0, 3.4, 26], [0, 4.6, 7], [0, 3.4, 25], f=44, S=14), [{'flicker': ['day', 'golden', 'sunset', 'night', 'sunset', 'golden'], 'at': 0, 'every': .25, 'sfx': False}, {'icon': 'clock', 'pos': [.5, .2], 'at': .05, 'dur': 1.5, 'size': 130}, *TICK('for', 12, .125, 1.1), SF('sand_pour', 0, .35)], props=[PR('tumbleweed', [-8, 0, 9.5], v=9.5)])
shot(55, 56, 'suburb', {'gary': A('determined', at=[.35, 0, 7.5], face=-6, blink=False, do=[X('asleep', 'blinked'), X('worried', 'blinked+.4')]), 'samd': A('determined', at=[-2.0, 0, 5.4], face=20)}, RAW([-.3, 4.7, 15.6], [-.1, 4.75, 7.5], [-.1, 4.8, 13.0], f=36, S=3), [SF('heartbeats', 0, .5), SF('pop_small', 'blinked', 2.0), SF('boing', 'blinked', .55), SF('pop_small', 'blinked+.4', 1.6)], mood='sunset')
# --------------------------------------------------------------- "You didn't."
shot(57, 58, 'suburb', {'gary': A('worried', at=[1.15, 0, 7.5], face=-50, do=[D('look', 0, 3, yaw=-.3), POSE(aR=[-2.3, 0, .5], at=.1, fade=.15)]), 'samd': A('confused', at=[-1.15, 0, 7.5], face=30)}, RAW([0, 4.4, 16], [0, 4.4, 7.5], [0, 4.4, 14.4], f=40, S=7), [SF('whisper', 0, .25)], mood='sunset')
shot(59, 59, 'suburb', {'gary': A('scared', at=[1.0, 0, 7.5], face=-16, do=[D('look', .1, .5, down=.5), X('terrified', 'didn\'t')]), 'samd': A('confused', at=[-1.7, 0, 6.6], face=24)}, RAW([.4, 4.6, 14.4], [.3, 4.5, 7.5], [.6, 4.7, 11.9], f=40, S=5), [SF('night_hit', 'didn\'t', .55), SF('gasp_m', 'didn\'t+.3', .6)], mood='sunset')
shot(60, 62, 'suburb', {'samd': A('grin', at=[0, 0, 7.5], do=[D('shrug', 'course', 1), X('nervous', 'did')]), 'gary': A('scared', at=[3.0, 0, 4.6], face=-25)}, RAW([-.3, 4.3, 15.6], [.3, 4.4, 7], [-.2, 4.3, 14.2], f=40, S=6), [SF('boop', 'did', .4)], mood='sunset')
shot(63, 65, 'suburb', {'samd': A('nervous', at=[0, 0, 7.5], eyes='front')}, RAW([0, 4.7, 12.6], [0, 4.75, 7.5], [0, 4.8, 10.8], f=40, S=3), [SF('heartbeats', 0, .6), SF('tick', 'right', 1.2)], mood='sunset')
# --------------------------------------------------------------- midnight
shot(66, 67, 'park', {'samd': A('shock', at=[-1.6, 0, 6.5], face=170), 'mia': A('shock', at=[1.5, 0, 6.7], face=190, scale=.78)}, RAW([-1.2, 2.0, 17.5], [0, 8.0, -8], [0, 2.6, 14.6], [0, 10.5, -9], f=62, S=18, ease='inout'), [SF('whoosh_long', 'clock', .5), SF('bell_tower', 'midnight-.03', 1.15), SF('boom_low', 'midnight', .25), SH(.14, 'midnight', .5)], mood='night', props=[TWR])
FLK = lambda e='shock', **k: {'gary': A(e, at=[-3.3, 0, 15.2], face=6, **k), 'mia': A(e, at=[3.1, 0, 15.6], face=-6, scale=.78, **k)}
LAMP = lambda on, **k: PR('floodlamp', [0, 0, -12], on=on, **k)
shot(68, 70, 'plaza', {'mayor': A('determined', at=[2.3, 0, 8.4], face=-20, do=[D('point', 'switched', 3, dir='up')]), 'samd': A('worried', at=[-2.5, 0, 9.2], face=15, do=[X('surprised', 'lamp')])}, RAW([0, 3.0, 23], [0, 8.6, 0], [0, 3.0, 21.5], f=60, S=18), [{'mood': 'lamp', 'at': 'lamp', 'sfx': False}, SF('drumroll_hit', 'mayor', .55), SF('breaker', 'lamp', 1.4), SF('flash', 'lamp', .5), SF('boom_low', 'lamp', .35), SH(.12, 'lamp', .3)], mood='night', props=[LAMP('lamp')], dof=0)
BIG = lambda e, do=None: {'n': 40, 'rows': 5, 'center': [0, 0, 3.5], 'yaw': 0, 'spacing': 2.9, 'expr': e, 'seed': 2, **({'do': do} if do else {})}
shot(71, 72, 'plaza', {**FLK(), 'samd': A('worried', at=[0, 0, 15.6])}, RAW([0, 25, 43], [0, 0, 11.5], [0, 22, 40], f=50, S=30), [SF('crowd_gasp', 0, .5), SF('whoosh_long', 0, .5)], mood='lamp', props=[LAMP(-5)], dof=0, crowd=BIG('worried'))
shot(73, 74, 'plaza', {**FLK(), 'samd': A('worried', at=[0, 0, 15.6])}, RAW([0, 15, 33], [0, .6, 16.4], [0, 13, 31], f=53, S=17), [SF('tick', .1, 1.2), SF('tick', .3, 1.2), SF('tick', .5, 1.2), SF('night_hit', 'shadows', .7)], mood='lamp', props=[LAMP(-5)], dof=0, crowd=BIG('worried', [D(None, 'shadows', 5, expr='shock')]))
shot(75, 75, 'plaza', {**FLK(), 'samd': A('worried', at=[0, 0, 15.6], do=[D('look', .15, 3, down=.6)])}, RAW([.8, 4.2, 27], [0, 3.9, 15.6], [.5, 4.2, 25.5], f=42, S=8), [SF('heartbeats', 0, .8)], mood='lamp', crowd=BIG('shock'), props=[LAMP(-5)])
shot(76, 78, 'plaza', {**FLK(), 'samd': A('shock', at=[0, 0, 15.6], do=[D('look', 0, 3, down=.6)])}, RAW([.6, 10.5, 27.5], [0, .5, 17.6], [0, 9.0, 26.0], [0, .6, 17.4], f=46, S=9), [SF('whoosh_long', 0, .35)], mood='lamp', crowd=BIG('shock'), props=[LAMP(-5)])
shot(79, 79, 'plaza', {**FLK(), 'samd': A('shock', at=[0, 0, 15.6], hatoff='me-.02')}, RAW([0, 4.9, 28], [0, 4.8, 15.6], [0, 4.9, 22.2], f=40, S=5, ease='out'), [SF('impact', 'me', .55), SF('crowd_gasp', 'me', .8), SF('gasp_f', 'me+.05', .6)], mood='lamp', crowd=BIG('shock', [PT('forward', 'me')]), props=[LAMP(-5)])
# --------------------------------------------------------------- the town gets deleted
shot(80, 82, 'suburb', {'sam': A('shock', at=[0, 0, 11], face=180), 'gran': A('terrified', at=[4, 0, 8], do=[{'do': 'run', 'at': 0, 'to': [18, 0, 8], 'dur': 2.2}]), 'mail': A('terrified', at=[-4, 0, 7], do=[{'do': 'run', 'at': 0, 'to': [-18, 0, 7], 'dur': 2.2}])}, RAW([2, 8, 34], [0, 5.4, -4], [1, 7, 30], f=58, S=28), [SF('glitch_b', 0, .6), SF('glitch_a', 'started', .5), SF('rubble_fall', 'vanish', .45), SF('wood_break', .3, .4)], mood='lamp', dof=0,
     del_={'1': [[0, 1.35, 1.5]], '5': [[.15, 1.35, 1.5]], '2': [[.3, 1.35, 1.3]], '4': [['started', 1.35, 1.1]], '3': [['started+.15', 1.1, 1.0]]})
shot(83, 84, 'school', {'sam': A('shock', at=[-1.5, 0, 7], face=180), 'mia': A('shock', at=[1.4, 0, 7.4], face=180, scale=.78)}, RAW([1.5, 4.6, 25], [0, 10, -10], [1.0, 4.6, 23.6], f=64, S=20), [SF('glitch_a', 0, .7), SF('roof_break', 'school', .55), SF('boom_low', 'school', .5)], mood='lamp', dof=0, del_={'building': [[0, 1.3, .95]]})
shot(85, 86, 'suburb', {'gary': A('sad', at=[.9, 0, 9], hold={'type': 'fork', 'dry': True}, do=[X('shock', 'soup')]), 'sam': A('worried', at=[-2.2, 0, 6.4], face=20)}, RAW([.4, 4.4, 17.4], [.2, 3.9, 8], [.5, 4.4, 15.6], f=42, S=7), [SF('glitch_b', 'soup', .5), SF('fork_clink', 'gary', .7), SF('pop', 'soup+.2', .7)], mood='lamp', props=[PR('table', [.9, 0, 11.0], scale=.9), PR('soupbowl', [.9, 2.1, 11.0], gone='soup')])
PIX = PR('pixels', [-1.3, 0, 8.6], n=60)
shot(87, 90, 'suburb', {'sam': A('sad', at=[-1.3, 0, 8.6], face=32, do=[X('cry', 'not')]), 'mia': A('worried', at=[1.4, 0, 8.6], face=-35, scale=.8)}, RAW([.2, 3.9, 18.2], [0, 3.9, 8.6], [.1, 3.9, 15.4], f=42, S=8), [SF('glitch_b', 'not', .28), SF('sob', 'real', .5)], mood='lamp', props=[PIX], del_={'3': [[0, 1.1, 1]]}, p0={'3': 1.1})
shot(91, 91, 'suburb', {'mia': A('calm', at=[.5, 0, 8.6], face=-8, scale=.8, do=[D('headshake', 'didn\'t', .7), X('smile', 'cry')]), 'sam': A('sad', at=[-1.7, 0, 6.8], face=25)}, RAW([.2, 3.7, 14.8], [0, 3.7, 8], [.2, 3.7, 13.2], f=40, S=5), None, mood='lamp', props=[PR('pixels', [-1.7, 0, 6.8], n=40)], del_={'3': [[0, 1.1, 1]]}, p0={'3': 1.1})
FB = lambda **k: PR('chalkart', [-1.2, 0, 9.6], kind='brother', size=4.4, lw=18, **k)
shot(92, 94, 'suburb', {'mias': A('sad', at=[1.5, 0, 8.4], face=-35, scale=.62, hold={'type': 'chalk'}, do=[D('kneel', 0, 9), D('look', 0, 9, down=.3)])}, RAW([1.6, 9.5, 18.6], [-.2, .9, 9.0], [1.0, 8.6, 17.4], f=44, S=8), [SF('chalk1', .1, 1), SF('chalk2', 'had', 1.1), SF('chalk1', 'she', .9)], mood='golden', props=[FB(t0=-.2, t1='said+.3')], out='flash')
shot(95, 96, 'suburb', {'mias': A('surprised', at=[2.0, 0, 8.6], face=-50, scale=.62, do=[X('happy', 'one'), D('cheer', 'one', 1.5)]), 'samc': A('grin', at=[-1.0, 0, 8.2], face=12, do=[D('appear', 'made', .3), D('wave', 'made+.3', 1.5)])}, RAW([1.0, 4.2, 18.6], [.2, 3.4, 8.4], [.8, 4.0, 17.2], f=42, S=8), [SF('harp_up', 'made-.1', .7), SF('pop', 'made', .9), {'sparkle': 'samc', 'at': 'made+.1', 'sfx': False}, SF('giggle', 'one+.15', .6)], mood='golden', props=[FB()])
# --------------------------------------------------------------- the chalk shadow
shot(97, 98, 'suburb', {'mia': A('determined', at=[.9, 0, 8.6], face=-10, scale=.8, hold={'type': 'chalk'}, do=[POSE(aR=[-2.5, 0, -.2], at='took', fade=.2), X('smile', 'chalk')]), 'sam': A('sad', at=[-1.6, 0, 7.2], face=25, do=[X('confused', 'chalk')])}, RAW([.3, 3.7, 16.0], [.1, 4.1, 8], [.4, 3.9, 14.4], f=42, S=6), [SF('swish', 'took', .5), SF('sparkle', 'chalk', .7)], mood='lamp', props=[PR('pixels', [-1.6, 0, 7.2], n=40)])
CS = lambda at, yaw, **k: PR('chalkshadow', at, yaw=yaw, **k)
shot(99, 100, 'suburb', {'sam': A('surprised', at=[-.3, 0, 5.6], face=0, do=[D('look', 0, 4, down=.35)]), 'mia': A('grin', at=[3.5, 0, 9.6], face=-75, scale=.8, hold={'type': 'chalk'}, do=[D('kneel', 0, 9), D('look', 0, 9, down=.3)])}, RAW([.6, 13.5, 21.5], [.3, .6, 9.0], [.3, 12.5, 20.5], f=48, S=10), [SF('chalk1', 0, 1.2), SF('chalk2', .3, 1.4), SF('chalk1', 'me', 1.2), SF('harp_up', 'shadow-.1', .6)], mood='lamp', props=[CS([-.3, .0, 5.8], 172, t0=0, t1='shadow+.25', len=8.4), PR('pixels', [-.3, 0, 5.6], n=40, until='shadow')])
shot(101, 102, 'suburb', {'sam': A('surprised', at=[-1.6, 0, 11], face=170), 'mia': A('surprised', at=[1.4, 0, 11.2], face=190, scale=.78)}, RAW([1, 7.5, 31], [0, 5.6, -4], [.5, 7.0, 28.5], f=58, S=28), [SF('harp_up', 'stopped+.05', .6, .8), SF('whoosh_long', 'stopped', .8), SF('thud', 'stopped+.42', .7)], mood='lamp', dof=0, props=[CS([-1.6, 0, 11.2], 30)],
     del_={'2': [[0, 1.0, .6], ['stopped', 0, .45]], '3': [[0, .8, .6], ['stopped', 0, .45]], '4': [[0, .9, .6], ['stopped', 0, .42]]}, p0={'2': .9, '3': .62, '4': .75})
shot(103, 104, 'plaza', {'mayor': A('thinking', at=[1.6, 0, 9], face=-15, do=[D('point', 0, 3), X('surprised', 'again')]), 'sam': A('nervous', at=[-2.2, 0, 7.6], face=20)}, RAW([.4, 4.1, 18.2], [.1, 4.5, 8], [.3, 4.1, 16.8], f=44, S=8), TICK('mayor', 7, .14, 1.1), mood='lamp', crowd={'n': 10, 'rows': 1, 'center': [0, 0, 3], 'yaw': 0, 'spacing': 2.6, 'expr': 'nervous'}, props=[CS([-2.2, 0, 7.8], 24)])
shot(105, 106, 'plaza', {'mayor': A('happy', at=[2.2, 0, 9], do=[D('armsup', 'hundred', 2)]), 'sam': A('grin', at=[-1.9, 0, 9.4], do=[D('armsup', 'closed', 2)]), 'mia': A('happy', at=[.2, 0, 10.2], scale=.78, do=[D('cheer', 'hundred', 2)])}, RAW([0, 4.4, 24], [0, 4.6, 6], [0, 4.4, 22], f=48, S=14), [SF('ding', 'hundred', .7), {'stamp': 'CASE CLOSED', 'at': 'closed', 'sfx': False}, SF('gavel_hit', 'closed+.28', 1.1), SF('stamp', 'closed+.28', .5), SF('applause', 'closed', .3)], mood='lamp', crowd={'n': 14, 'rows': 2, 'center': [0, 0, 5], 'yaw': 0, 'spacing': 2.6, 'expr': 'happy', 'do': [D('cheer', 'hundred', 4)]}, props=[CS([-1.9, 0, 9.6], 200)])
# --------------------------------------------------------------- happy end
DCS = lambda **k: CS([-1.0, 0, 7.8], 208, wag=True, len=5.8, **k)
shot(107, 108, 'suburb', {'sam': A('grin', at=[-1.0, 0, 7.6], face=10, do=[D('point', 'shadow', 2, dir='down')])}, RAW([.6, 9.0, 24], [.2, 2.2, 8.5], [.5, 8.6, 22.6], f=44, S=9), [SF('day_chime', 0, .5), SF('pop', 'shadow', .6)], props=[DCS()])
shot(109, 110, 'suburb', {'sam': A('grin', at=[-1.0, 0, 7.6], face=30, do=[D('look', 0, 3, down=.4)])}, RAW([.6, 13, 20.5], [.3, 0, 12.4], [.6, 11.2, 19.6], f=42, S=8), [SF('dogs_bark', 'ears-.02', .35, 1.3)], props=[DCS()])
shot(111, 111, 'suburb', {'sam': A('touched', at=[-1.0, 0, 7.6], face=8, do=[D('hug', .1, 2)]), 'mia': A('happy', at=[-3.6, 0, 7.8], face=20, scale=.78, do=[D('cheer', 0, 2)])}, RAW([0, 4.0, 19.0], [-.2, 3.2, 8], [0, 3.9, 17.6], f=44, S=9), [SF('sparkle', 'love', .6)], props=[DCS(), DOG([2.6, 0, 9.2], yaw=-60, scale=1.2)])
shot(112, 113, 'suburb', {'sam': A('smirk', at=[0, 0, 7.6], eyes='front', do=[D('point', 'believe', 2)])}, RAW([-.5, 4.5, 14.4], [0, 4.5, 7.6], [-.2, 4.6, 12.6], f=42, S=5), [SF('boop', 'believe', .5)], props=[CS([0, 0, 7.8], 205, wag=True)])
AR = lambda x, y, d, at=.03: {**ST('arrow', at, [x, y], .2, dir=d), 'sfx': False}
shot(114, 114, 'plaza', MSHOT['cast'], MSHOT['cam'], [AR(.72, .17, 270), SF('tape', 0, 1.0), SF('glitch_b', 0, .3)], **{'in': 'glitch'})
shot(115, 115, 'kitchen', KIT['cast'], KIT['cam'], [AR(.72, .17, 270), SF('camera', 0, .9), SF('glitch_a', 0, .2)], props=[PR('soupbowl', [-.7, 2.62, 2.0], scale=.9)], **{'in': 'glitch'})
shot(116, 117, 'suburb', {'sam': A('calm', at=[0, 0, 7.6], eyes='front', do=[X('smirk', 'once')])}, RAW([0, 4.7, 12.4], [0, 4.75, 7.6], [0, 4.85, 9.6], f=40, S=3), [SF('heartbeats', 0, .6), SF('tick', 'once', 1.2)])
shot(118, 120, 'suburb', {'gary': A('grin', at=[1.0, 0, 9], hold={'type': 'fork'}, do=[D('eat', 0, 9)]), 'sam': A('grin', at=[-2.1, 0, 6.2], face=12, do=[D('wave', 0, 9)])}, RAW([.4, 4.4, 18.4], [.0, 3.9, 8], [.3, 4.4, 16.8], f=42, S=8), [SF('slurp', 'watching', 1.2), SF('fork_clink', 'busy', .9), SF('slurp', 'gary+.1', 1.1, .9)], props=[PR('table', [1.0, 0, 11.0], scale=.9), PR('soupbowl', [1.0, 2.1, 11.0]), CS([-2.1, 0, 6.4], 150)])
shot(121, 123, 'suburb', {'sam': HS['sam']('smirk', [POSE(aR=[-2.45, 0, .5], at=.05, dur=1.0, fade=.12), X('shock', 'because')]), 'gary': HS['gary']('smile', [X('shock', 'because')]), 'mia': HS['mia']('smile', [X('shock', 'because')])}, RAW([-2.4, 4.2, 15.8], [-2.2, 4.6, 8], [0, 3.6, 24.5], [0, 6.4, 0], f=50, f1=56, S=17, ease='inout'), [SF('whisper', 0, .3), SF('riser', 'because-.1', .5), SF('glitch_b', 'because', .5)], dof=0, del_={'3': [['because', .32, .55]]}, crowd=HCR('smile', [D(None, 'because', 4, expr='shock')]))
for s in shots:
    if 'del_' in s: s['del'] = s.pop('del_')
    s.pop('music', None)
# pull back (9:16 is narrow), light, houses across the street out of the way of the camera
PULL = {3: 1.38, 4: 1.35, 5: 1.38, 15: 1.32, 19: 1.35, 21: 1.35, 22: 1.35, 25: 1.35, 31: 1.14, 34: 1.3, 42: 1.22, 49: 1.45, 57: 1.28, 59: 1.3, 75: 1.1, 85: 1.38, 87: 1.28, 91: 1.25, 92: 1.12, 95: 1.3, 97: 1.25, 103: 1.35, 111: 1.15, 118: 1.2}
EXPO = {71: 1.25, 73: 1.3, 75: 1.3, 76: 1.3, 79: 1.3, 87: 1.3, 91: 1.3, 97: 1.3, 99: 1.35, 103: 1.3, 105: 1.6, 85: 1.25, 39: 1.5}
GONE = {str(i): [[0, 1.35, 1]] for i in (1, 2, 3, 4, 5)}
for s in shots:
    c = s['c'][0]; k = PULL.get(c); r = (s.get('cam') or s.get('camera') or {}).get('raw')
    if k and r:
        for e in ('from', 'to'): r[e]['pos'] = [round(l + (p - l) * k, 3) for p, l in zip(r[e]['pos'], r[e]['look'])]
        r['S'] *= k
    if c in EXPO: s['exposure'] = EXPO[c]
    if s['set'] == 'suburb': s['hide'] = [7, 8, 9, 10, 11]
    if c in (85, 87, 91, 97, 99): s['del'] = GONE; s['p0'] = {i: 1.35 for i in GONE}
    if 45 < c < 66 and s.get('mood') == 'sunset' or c == 92 or c == 95: s['mood'] = 'golden'
M_ = lambda at, mood, gain=1, cut=True: {'at': at, 'mood': mood, 'gain': gain, 'cut': cut}
story = {'title': "In This Town One Neighbor Is Fake", 'fps': 30, 'width': 720, 'height': 1280, 'tail': 0, 'style': {'caption': {'preset': 'bold'}},
  'cast': {'sam': SAM, 'samd': SAMD, 'samc': {**SAM, 'crayon': True}, 'mia': MIA, 'mias': MIA, 'gary': GARY, 'mayor': MAYOR, 'mail': MAIL, 'gran': GRAN, 'baker': BAKER, 'cop': {'preset': 'cop'}},
  'music': [M_('c0', 'tension', 1.2), M_(1.3, 'mystery', .01), M_(1.62, 'tension', 1.2), M_('c10', 'mystery', .15), M_('c15', 'funny', 1, True), M_('c26', 'happy', .9, False), M_('c37', 'funny', 1, False), M_('c45', 'spooky', 1, True), M_('c49', 'tension', .9), M_('c57', 'mystery', .2), M_('c66', 'tension', 1.1), M_('c75', 'mystery', .15), M_('c80', 'chase', 1.1), M_('c87', 'sad', 1, True), M_('c97', 'wonder', 1, False), M_('c105', 'happy', 1.05, True), M_('c112', 'funny', .8, False), M_('c116', 'mystery', .2), M_('c118', 'funny', .9), M_('c121', 'tension', .9)],
  'shots': shots}
json.dump(story, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'story.json'), 'w'), indent=1)
N = 124; print(len(shots), 'shots'); n = [i for s in shots for i in range(s['c'][0], s['c'][1] + 1)]; assert n == list(range(N)), [(a, b) for a, b in zip(n, range(N)) if a != b][:3]
bad = [i + 1 for i, s in enumerate(shots) if not any(k.startswith('sam') for k in s.get('cast', {}))]; print('shots without Sam:', bad)
