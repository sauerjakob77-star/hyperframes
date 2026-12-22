"""Writes story.json for "Sleeping Is Illegal"."""
import json, os
shots = []
def shot(a, b, set_, cast=None, cam=None, fx=None, **k):
    s = {'c': [a, b], 'set': set_}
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
def ST(n, at, pos, size=.26, **k): return {'sticker': n, 'at': at, 'pos': pos, 'size': size, **k}
def POP(t, at, color='#ffd21f', pos=(.5, .24), size=.15, **k): return {'pop': t, 'at': at, 'color': color, 'pos': list(pos), 'size': size, **k}
NOTES = lambda at=0: [ST('music', at, [.2, .24], .2, sfx=False), ST('music', at if at else .35, [.82, .17], .16, sfx=False)]
TUBES = lambda awake=None, skip=(): {n: A('asleep', f'tube{i}', scale=.72, **({'do': awake} if awake else {})) for i, n in enumerate(['z1', 'z2', 'z3', 'z4', 'grandma', 'z6'], 1) if i not in skip}
POWER = {'screen': 'SLEEP POWER 99%'}
sb = [0, .3, 3.6]
# --- hook
shot(0, 1, 'suburb', {'dad': A('asleep', at=sb, do=[D('sleepstand', 0, 3)])}, C('dad', 'medium', angle='low', look=[0, 1.3, 0], amount=.1), [{'icon': 'zzz', 'pos': [.74, .3], 'at': 0, 'dur': 1.3}, POP('SLEEPING', 'sleeping', size=.15, pos=(.5, .12))], extras={'walkers': 0})
shot(2, 2, 'suburb', {'dad': A('shock', at=sb, do=[D('panic', .1, 2)]), 'cop1': A('furious', at=[-3.1, .3, 3.9], face='dad', do=[D('grab', 0, 2)]), 'cop2': A('angry', at=[3.1, .3, 3.9], face='dad', do=[D('grab', 0, 2)])}, C('dad', 'full', angle='low', look=[0, 1.6, 0]), [ST('cross', 'illegal', [.5, .15], .34, slam=True, gain=.55), {'shake': .12, 'at': 'illegal'}], extras={'walkers': 0})
shot(3, 4, 'living_room', {'girl': A('sleepy', 'sofa', do=[X('asleep', 'eyes')])}, C('girl', 'close'), [ST('moon', 'night', [.8, .17], .24)], mood='night')
shot(5, 6, 'living_room', {'girl': A('asleep', 'sofa', do=[D('vanish', 'gone')])}, C('girl', 'full', **{'from': 'front-right'}), [{'punch': .12, 'at': 'gone'}, ST('exclaim', 'gone+0.15', [.5, .22], .28)])
# --- world
shot(7, 8, 'suburb', {'cop1': A('angry', at=[-3.6, .3, 4.4], face='front', do=[D('armscross', 0, 3, hold=True)]), 'cop2': A('angry', at=[3.6, .3, 4.4], face='front', do=[D('armscross', 0, 3, hold=True)])}, C([0, 3.2, 2.6], 'wide', angle='high'), [{'stamp': 'BANNED', 'at': 'bed'}], props=[{'type': 'bed', 'at': [0, .3, 1.8]}], extras={'walkers': 0})
shot(9, 10, 'kitchen', {'baby': A('surprised', 'center', scale=.62, hold='cup', do=[D('eat', 0, 1.4), X('dizzy', 'coffee')])}, C([1.5, 3.3, 3], 'medium'), [{'shake': .06, 'at': 'coffee', 'dur': .8}, ST('bolt', 'coffee', [.8, .2], .22)])
shot(11, 13, 'classroom', {'teacher': A('surprised', at=[0, 0, 5], face='front', blink=False, eyes='up', do=[D('tremble', 'tape', 1)])}, C('teacher', 'medium', crash={'at': 'open', 'shot': 'close', 'dur': .3}), [])
shot(14, 15, 'suburb', {'sam': A('worried', 'sidewalk', do=[D('headshake', 0, .8)])}, C('sam', 'close', **{'from': 'front-right'}), [], mood='overcast', extras={'walkers': 0})
shot(16, 17, 'kitchen', {'mom': A('blank', at=[-2.4, 0, 4], face=20, do=[D('shrug', 'forgets', 1.0), X('confused', 'forgets')]), 'dad2': A('blank', at=[2.4, 0, 4], face=-20, do=[D('shrug', 'forgets+0.1', 1.0), X('confused', 'forgets')])}, C(['mom', 'dad2'], 'full'), [{'icon': 'question', 'on': 'mom', 'at': 'forgets'}, {'icon': 'question', 'on': 'dad2', 'at': 'forgets+0.15', 'sfx': False}])
shot(18, 19, 'plaza', {'lost': A('cry', at=[0, 0, 13.5], do=[D('vanish', 'existed')], ghost=True), 'p1': A('smile', at=[-6, 0, 12.6], do=[D('walk', 0, 1.7, to=[-2.6, 0, 12.6], face='left')]), 'p2': A('smile', at=[6, 0, 12.8], do=[D('walk', 0, 1.7, to=[2.7, 0, 12.8], face='right')])}, C('lost', 'full'), [])
shot(20, 21, 'plaza', {'sam': A('determined', at=[0, 0, 12.5])}, C('sam', 'medium', crash={'at': 'me', 'shot': 'close', 'dur': .25}), [], extras={'crowd': {'n': 18, 'rows': 3, 'center': [0, 0, 5.5], 'yaw': 0, 'expr': 'sleepy'}})
# --- sam's secret
shot(22, 23, 'suburb', {'sam': A('grin', 'sidewalk', do=[D('wave', 0, 1.1)])}, C('sam', 'cowboy', **{'from': 'front-left'}), [], extras={'walkers': 0})
shot(24, 25, 'suburb', {'sam': A('nervous', 'sidewalk', do=[{'eyes': 'left', 'at': 0}, {'eyes': 'right', 'at': 'secret'}])}, C('sam', 'close', **{'from': 'front-right'}), [ST('lock', 'secret', [.8, .12], .2)], extras={'walkers': 0})
shot(26, 26, 'closet', {'sam': A('asleep', 'nest')}, C('sam', 'medium', angle='high'), [{'icon': 'zzz', 'on': 'sam', 'at': 'nap', 'dur': .6}])
shot(27, 28, 'school', {'sam': A('smile', 'steps', do=[D('run', 0, 1.3, to=[0, 0, 5], face='front')], backpack='#e8352e')}, C([0, 3.4, 3], 'wide', 'pull', angle='low'), [])
shot(29, 30, 'closet', {'sam': A('sleepy', 'nest', do=[D('yawn', 0, 1.1)])}, C('sam', 'full', angle='high'), [], mood='night')
shot(31, 32, 'closet', {'grandma': A('smile', 'left', face=30), 'sam': A('sleepy', at=[2.2, 0, -.3], base='sit', face=-10, seat=.12)}, C(['grandma', 'sam'], 'full', angle='high', fov=70), [{'sfx': 'lullaby', 'at': 0, 'gain': 1.1}] + NOTES('hums'))
shot(33, 33, 'closet', {'grandma': A('happy', 'center', do=[D('nod', 0, 1)])}, C('grandma', 'close'), NOTES())
shot(34, 35, 'closet', {'sam': A('sleepy', 'nest', do=[X('asleep', 'seconds')])}, C('sam', 'close'), [ST('clock', 'ten', [.8, .16], .22), POP('10 SEC', 'ten', pos=(.42, .17), size=.13)])
# --- grandma is taken
shot(36, 37, 'living_room', {'grandma': A('sleepy', 'sofa', do=[D('yawn', 'yawned', .95)])}, C('grandma', 'medium', **{'from': 'front-right'}), [POP('ONE NIGHT', 0, '#7fdcff', (.5, .15), .12, dur=.9)], mood='night')
shot(38, 39, 'living_room', {'grandma': A('sleepy', 'sofa', talk=True)}, C('grandma', 'close'), [], mood='night')
shot(40, 40, 'living_room', {'grandma': A('asleep', 'sofa')}, C('grandma', 'extreme'), [], mood='night')
shot(41, 42, 'living_room', {'sam': A('smile', 'door', do=[D('walk', 0, 1.5, to=[.5, 0, .6], face='sofa')])}, C(['sam', 'sofa'], 'full', **{'from': 'front-right'}), [])
shot(43, 43, 'living_room', {'sam': A('shock', at=[.5, 0, .6], face='front', do=[D('gasp', 'empty', .7, gain=.45)])}, C('sam', 'close'), [ST('broken', 'empty', [.8, .17], .22, gain=.4), {'shake': .08, 'at': 'empty'}])
shot(44, 46, 'kitchen', {'sam': A('worried', at=[2.4, 0, 3.6], face=-50, talk=['start', 'Grandma+0.4'], do=[D('talk', 0, 1)]), 'mom': A('smile', at=[-2.4, 0, 3.6], face=50)}, C(['sam', 'mom'], 'full'), [])
shot(47, 48, 'kitchen', {'mom': A('blank', 'center', talk=['Who', 'end'], do=[X('confused', 'Who')])}, C('mom', 'close'), [ST('question', 'Who', [.8, .17], .24), {'punch': .12, 'at': 'Who'}])
shot(49, 50, 'suburb', {'sam': A('thinking', 'sidewalk', do=[X('surprised', 'got')])}, C('sam', 'close', **{'from': 'front-left'}), [ST('exclaim', 'got', [.8, .17], .24, sfx='ding')], mood='golden', extras={'walkers': 0})
shot(51, 52, 'plaza', None, C('crowd', 'wide', angle='high'), [ST('brain', 'brains', [.5, .2], .26), ST('cross', 'forget', [.5, .2], .3)], extras={'crowd': {'n': 21, 'rows': 3, 'center': [0, 0, 16], 'yaw': 0, 'expr': 'sleepy', 'do': [{'do': 'sleepy', 'at': 0}]}})
shot(53, 53, 'suburb', {'sam': A('smirk', 'sidewalk', do=[D('point', 0, 1.2, dir='up')])}, C('sam', 'medium', angle='low', look=[0, 1.2, 0]), [ST('brain', 0, [.36, .12], .2), ST('check', .3, [.66, .12], .2)], mood='golden', extras={'walkers': 0})
# --- the plan
road = [0, 0, 9.4]
shot(54, 54, 'suburb', {'sam': A('determined', at=[-4.5, 0, 9.4], do=[D('walk', 0, .95, to=[0, 0, 9.4], face='front')])}, C([0, 3, 9], 'wide', 'crane-down'), [POP('THAT NIGHT', 0, '#7fdcff', size=.13)], mood='night', extras={'walkers': 0})
LIE = dict(at=road, base='lie', face=90)
shot(55, 57, 'suburb', {'sam': A('calm', **LIE)}, C([0, 2.6, 9.4], 'full', 'orbit-left', angle='high'), [], mood='night', extras={'walkers': 0})
shot(58, 59, 'suburb', {'sam': A('calm', do=[X('asleep', 'closed')], **LIE)}, {'raw': {'from': {'pos': [-2.6, 6.2, 12.2], 'look': [-2.4, .8, 9.4], 'fov': 42}, 'to': {'pos': [-2.6, 5.2, 11.6], 'look': [-2.4, .8, 9.4], 'fov': 42}, 'S': 5}}, [], mood='night', extras={'walkers': 0})
shot(60, 61, 'suburb', {'sam': A('asleep', at=[5, 0, 9.4], base='lie', face=90)}, {'raw': {'from': {'pos': [6.5, 3.4, 20], 'look': [.4, 2, 8.6], 'fov': 62}, 'to': {'pos': [5.5, 2.8, 18.6], 'look': [.4, 2, 8.6], 'fov': 62}, 'S': 16}}, [{'sfx': 'whoosh_long', 'at': 0}, {'shake': .08, 'at': 'stopped'}], props=[{'type': 'car', 'at': [-26, 0, 8.4], 'color': '#121216', 'yaw': 0, 'move': {'to': [-4, 0, 8.4], 'at': 0, 'dur': 1.05}}], mood='night', extras={'walkers': 0})
shot(62, 63, 'suburb', {'sam': A('asleep', **LIE), 'cop1': A('angry', at=[-4.2, 0, 7.6], face=60, do=[D('walk', 0, .5, to=[-2.8, 0, 7.4], face=20), D('grab', 'grabbed', 1)]), 'cop2': A('angry', at=[4, 0, 7.6], face=-60, do=[D('walk', 0, .5, to=[2.4, 0, 7.4], face=-20), D('grab', 'grabbed', 1)])}, {'raw': {'from': {'pos': [1.5, 5, 20], 'look': [-.4, 2.8, 8], 'fov': 50}, 'to': {'pos': [1, 4.4, 18], 'look': [-.4, 2.6, 8], 'fov': 50}, 'S': 11}}, [{'shake': .1, 'at': 'grabbed', 'sfx': 'impact'}], props=[{'type': 'car', 'at': [-7.5, 0, 8.4], 'color': '#121216'}], mood='night', extras={'walkers': 0})
shot(64, 66, 'suburb', {'sam': A('asleep', do=[X('wink', 'faking-0.15')], **LIE)}, {'raw': {'from': {'pos': [-2.6, 5.4, 11.8], 'look': [-2.4, .8, 9.4], 'fov': 40}, 'to': {'pos': [-2.6, 4.6, 11.2], 'look': [-2.4, .8, 9.4], 'fov': 40}, 'S': 5}}, [{'punch': .12, 'at': 'faking', 'sfx': 'ding'}], mood='night', extras={'walkers': 0})
# --- the lab
G = lambda z0, z1, dur, y=4.9: {'cop1': A('angry', at=[-1.9, 0, z0], face='back', do=[D('walk', 0, dur, to=[-1.9, 0, z1], face='back'), D('hold', 0, dur, up=True)]), 'cop2': A('angry', at=[1.9, 0, z0], face='back', do=[D('walk', 0, dur, to=[1.9, 0, z1], face='back'), D('hold', 0, dur, up=True, arm='L')]), 'sam': A('asleep', at=[0, y, z0], base='lie', face=90, do=[D('slide', 0, dur, to=[0, y, z1], face=90)])}
shot(67, 69, 'plaza', G(18, 13, 1.8), {'raw': {'from': {'pos': [7, 8.5, 35], 'look': [-.6, 9.4, 6], 'fov': 58}, 'to': {'pos': [6, 9, 32], 'look': [-.6, 9.8, 6], 'fov': 58}, 'S': 24}}, [ST('clock', 'clock', [.8, .16], .2)], props=[{'type': 'clocktower', 'at': [0, 0, 3]}], mood='night', extras={'walkers': 0})
shot(70, 71, 'lab', {**G(12, 7, 1.3), **TUBES(skip=(6,))}, {'raw': {'from': {'pos': [8, 9.6, 24], 'look': [-2, 4, 4], 'fov': 58}, 'to': {'pos': [7, 9, 20], 'look': [-3, 4, 1], 'fov': 58}, 'S': 24}}, [{'sfx': 'boom_low', 'at': 0, 'gain': .6}], setOpts=POWER)
shot(72, 73, 'lab', TUBES(skip=(6,)), {'raw': {'from': {'pos': [-5.5, 4.6, 15], 'look': [-12, 3.9, -2], 'fov': 60}, 'to': {'pos': [-6, 4.4, 11], 'look': [-12, 3.9, -4], 'fov': 60}, 'S': 14}}, [])
shot(74, 75, 'lab', TUBES(skip=(6,)), {'raw': {'from': {'pos': [-5, 3.6, 6], 'look': [-12, 3.6, 4], 'fov': 50}, 'to': {'pos': [-5, 3.6, -2.6], 'look': [-12, 3.6, -3.8], 'fov': 50}, 'S': 8}}, [])
shot(76, 77, 'lab', TUBES(skip=(6,)), {'raw': {'from': {'pos': [-6.2, 4.0, 4.8], 'look': [-12, 3.7, 4], 'fov': 40}, 'to': {'pos': [-7.2, 4.0, 4.6], 'look': [-12, 3.8, 4], 'fov': 40}, 'S': 6}}, [{'icon': 'zzz', 'pos': [.66, .24], 'at': 'sleeping', 'dur': .7}])
shot(78, 78, 'lab', TUBES(skip=(6,)), {'raw': {'from': {'pos': [5.4, 4.2, -3.2], 'look': [12, 3.8, -4], 'fov': 40}, 'to': {'pos': [7.4, 4.2, -3.6], 'look': [12, 4.0, -4], 'fov': 40}, 'S': 5}}, [ST('broken', 'Grandma', [.8, .17], .22), {'punch': .1, 'at': 'Grandma'}])
shot(79, 80, 'lab', {'mayor': A('evil', at=[0, 0, -15], face='front', do=[D('walk', .1, 2.0, to=[0, 0, -9.5], face='front')])}, {'raw': {'from': {'pos': [2.2, 1.2, 3], 'look': [0, 4.2, -10], 'fov': 46}, 'to': {'pos': [1.2, 1.0, 1], 'look': [0, 4.2, -10], 'fov': 46}, 'S': 12}}, [{'sfx': 'riser', 'at': 0, 'gain': .6}], setOpts=POWER, tint='#5a4a9a')
shot(81, 82, 'lab', {'mayor': A('evil', at=[0, 0, -9], face='front', do=[D('handsonhips', 0, 2, hold=True)])}, C('mayor', 'cowboy', angle='low'), [POP('NIGHT\nMAYOR', 'Night', '#b27cff', (.5, .17), .14, sfx='night_hit'), {'shake': .08, 'at': 'Night'}], setOpts=POWER)
shot(83, 83, 'lab', {'mayor': A('evil', at=[0, 0, -9], talk=True)}, C('mayor', 'close', **{'from': 'front-left'}), [], setOpts=POWER)
shot(84, 86, 'lab', {'mayor': A('angry', at=[0, 0, -9], talk=['start', 'years+0.4'], blink=False)}, C('mayor', 'close', dutch=7), [POP('100 YEARS', 'hundred', '#ff4d4d', (.5, .13), .12), ST('clock', 'said', [.8, .24], .2)], setOpts=POWER)
shot(87, 88, 'lab', {'mayor': A('evil', at=[0, 0, -10], talk=True, do=[D('cheer', 'everyone', 1.2, sfx=False)]), **TUBES(skip=(6,))}, C('mayor', 'wide', 'pull', angle='low'), [], setOpts=POWER)
shot(89, 89, 'lab', {'mayor': A('evil', at=[0, 0, -9], talk=['start', 'sleep+0.4'])}, C('mayor', 'close', **{'from': 'front-right'}), [ST('bolt', 'sleep', [.8, .17], .22)], setOpts=POWER)
shot(90, 90, 'lab', {'mayor': A('evil', at=[3, 0, -2], face=50, do=[D('point', 0, 2, hold=True)])}, C('mayor', 'cowboy', **{'from': -40}), [])
shot(91, 92, 'lab', {}, {'raw': {'from': {'pos': [2, 4.6, 8], 'look': [12, 4, 4], 'fov': 50}, 'to': {'pos': [5, 4.2, 6], 'look': [12, 4, 4], 'fov': 46}, 'S': 10}}, [ST('arrow', 'last', [.5, .16], .24, dir=-90), {'sfx': 'boom_low', 'at': 'empty', 'gain': .5}])
shot(93, 94, 'lab', {'mayor': A('evil', at=[0, 0, -9], talk=True, do=[D('point', 0, 2, hold=True)])}, C('mayor', 'close', angle='low'), [{'punch': .14, 'at': 'yours'}, {'shake': .07, 'at': 'yours'}], setOpts=POWER)
# --- the lullaby
SP = [0, 0, 2]
shot(95, 95, 'lab', {'sam': A('terrified', at=SP, do=[D('tremble', 0, 2)])}, C('sam', 'full', angle='high'), [{'icon': 'sweat', 'on': 'sam', 'at': 'shook'}])
shot(96, 97, 'lab', {'sam': A('worried', at=SP, do=[D('shrug', 0, 1)])}, C('sam', 'cowboy', **{'from': 'front-right'}), [ST('sword' if False else 'no', 'weapon', [.8, .17], .22)])
shot(98, 99, 'closet', {'grandma': A('smile', 'center', do=[D('nod', 0, 2)])}, C('grandma', 'close'), NOTES('lullaby'), **{'in': 'flash'})
shot(100, 100, 'lab', {'sam': A('calm', at=SP, talk=True)}, C('sam', 'close'), [{'sfx': 'lullabylong', 'at': .1, 'gain': 1.25}] + NOTES('hummed'))
MP = [0, 0, -9]
shot(101, 102, 'lab', {'mayor': A('strain', at=MP, do=[D('tremble', 'twitched-0.1', 1)])}, C('mayor', 'extreme'), [{'shake': .05, 'at': 'twitched', 'dur': .6}], setOpts=POWER)
shot(103, 104, 'lab', {'mayor': A('dizzy', at=MP, do=[D('crouch', 'knees', .5), D('panic', 'wobbled', .8)])}, C('mayor', 'full', angle='low'), [{'sfx': 'boing', 'at': 'wobbled', 'gain': .6}], setOpts=POWER)
shot(105, 106, 'lab', {'mayor': A('angry', at=MP, talk=['start', 'that+0.5'], do=[X('sleepy', 'that+0.5'), D('yawn', 'yawned-0.35', 1.1)])}, C('mayor', 'medium'), [], setOpts=POWER)
shot(107, 107, 'lab', {'sam': A('smirk', at=SP, do=[D('point', 0, 1)])}, C('sam', 'medium', angle='low', look=[0, 1.4, 0]), [POP('3', 'Three', size=.3, pos=(.5, .13))])
shot(108, 108, 'lab', {'mayor': A('sleepy', at=MP, do=[D('sleepy', 0, 1.2)])}, C('mayor', 'close'), [POP('2', 'Two', size=.3, pos=(.5, .15))], setOpts=POWER)
shot(109, 109, 'lab', {'mayor': A('asleep', at=MP, do=[D('sleepstand', 0, 1)])}, C('mayor', 'extreme'), [POP('1', 'One', size=.3, pos=(.5, .15))], setOpts=POWER)
shot(110, 110, 'lab', {'mayor': A('asleep', at=MP, do=[D('fall', 0, .3, hold=True, dir='back', face='asleep'), X('asleep', .3)])}, {'raw': {'from': {'pos': [6.5, 3.4, -1], 'look': [0, 2.6, -11], 'fov': 50}, 'to': {'pos': [6, 3.2, -2], 'look': [0, 1.8, -11.5], 'fov': 50}, 'S': 11}}, [{'shake': .2, 'at': .2}], setOpts=POWER)
ML = dict(at=[2.4, 0, -8], base='lie', face=90)
shot(111, 112, 'lab', {'mayor': A('asleep', **ML)}, {'raw': {'from': {'pos': [.6, 6.6, -3.4], 'look': [.4, .8, -8], 'fov': 46}, 'to': {'pos': [.4, 5.4, -4], 'look': [.2, .8, -8], 'fov': 46}, 'S': 7}}, [{'icon': 'zzz', 'pos': [.6, .24], 'at': 'asleep'}])
shot(113, 114, 'lab', {'sam': A('smirk', at=SP, do=[D('armscross', 0, 2, hold=True)])}, C('sam', 'medium', **{'from': 'front-left'}), [])
shot(115, 116, 'lab', {'sam': A('smirk', at=[-2.5, 0, -11.2], face='front', do=[{'eyes': 'down', 'at': 0}]), 'mayor': A('asleep', **ML)}, C([0, 2.8, -9], 'full', angle='high'), [])
shot(117, 118, 'lab', {'mayor': A('asleep', do=[D('vanish', 'Poof')], **ML)}, C([.6, 1.6, -7.4], 'full', angle='high', **{'from': 'front-right'}), [POP('POOF!', 'Poof', '#b27cff', (.5, .3), .2, sfx=False), {'shake': .1, 'at': 'Poof'}, {'flash': True, 'at': 'Poof', 'color': '#b27cff'}])
# --- everyone back
ROW = {'raw': {'from': {'pos': [-5.2, 4.6, 14], 'look': [-12, 3.9, -3], 'fov': 60}, 'to': {'pos': [-5.6, 4.4, 11.5], 'look': [-12, 3.9, -3], 'fov': 60}, 'S': 14}}
shot(119, 119, 'lab', TUBES(skip=(6,)), ROW, [{'shake': .12, 'at': 0, 'dur': .7}, {'sfx': 'riser', 'at': 0, 'gain': .5}])
shot(120, 120, 'lab', {k: {**v, 'expr': 'happy'} for k, v in TUBES([D('cheer', 0, 2, sfx=False)], skip=(6,)).items()}, ROW, [{'flash': True, 'at': 0}, {'shake': .2, 'at': 0, 'dur': .5, 'sfx': 'boom_low'}], setOpts={'open': True})
SL = [(-6, 1, 20), (-2.5, -1.5, 80), (3, .5, 140), (7, -1, 60), (-5, 9.5, 95), (1.5, 10, 85), (7.5, 9, 110)]
sleepers = {f'n{i}': A('asleep', at=[x, .02, z], base='lie', face=f) for i, (x, z, f) in enumerate(SL)}
shot(121, 122, 'suburb', sleepers, {'raw': {'from': {'pos': [2, 9, 26], 'look': [0, 2, 3], 'fov': 52}, 'to': {'pos': [1, 11, 24], 'look': [0, 1.5, 4], 'fov': 52}, 'S': 24}}, [{'icon': 'zzz', 'pos': [.3, .3], 'at': 'slept'}], mood='night', extras={'walkers': 0})
shot(123, 124, 'suburb', {**sleepers, 'cop1': A('asleep', at=[-2.6, .3, 4.2], do=[D('sleepstand', 0, 3)]), 'cop2': A('asleep', at=[2.6, .3, 4.2], do=[D('sleepstand', 0, 3)])}, C(['cop1', 'cop2'], 'full'), [POP('3 DAYS', 'three', size=.16, pos=(.5, .18)), {'flicker': ['golden', 'night'], 'every': .28, 'at': 0, 'sfx': 'tick'}], extras={'walkers': 0})
shot(125, 125, 'living_room', {'grandma': A('happy', 'sofa')}, C('grandma', 'close'), [{'sfx': 'lullabyend', 'at': 0, 'gain': .9}], mood='golden')
shot(126, 126, 'living_room', {'grandma': A('sleepy', 'sofa', do=[D('yawn', 0, .85)])}, C('grandma', 'cowboy', **{'from': 'front-right'}), [], mood='golden')
shot(127, 128, 'living_room', {'grandma': A('asleep', 'sofa', do=[D('sleepstand', 0, 5)]), 'sam': A('smile', 'sofa2', offset=[0, 0, 2.4], do=[X('asleep', 'minutes'), D('sleepstand', 'minutes', 4)])}, {'raw': {'from': {'pos': [7.2, 5, 3.6], 'look': [-5.2, 4.2, 1.7], 'fov': 58}, 'to': {'pos': [5.6, 4.7, 3], 'look': [-5.2, 4.0, 1.7], 'fov': 58}, 'S': 10}}, [POP('5:00', 'five', '#7fdcff', (.5, .2), .17), {'icon': 'zzz', 'on': 'grandma', 'at': 'minutes', 'dur': 1.4}], mood='golden', out='fade')
story = {
  'title': 'In This Town, Sleeping Is Illegal', 'fps': 30, 'width': 720, 'height': 1280, 'tail': 1.2,
  'style': {'caption': {'preset': 'bold'}},
  'cast': {
    'sam': {'preset': 'hero'}, 'grandma': {'preset': 'grandma', 'skin': '#d9a47c', 'hairColor': '#b9b9c2', 'shirt': '#b0609a'}, 'mom': {'preset': 'mom', 'skin': '#e0ab82'}, 'dad': {'preset': 'dad'}, 'dad2': {'preset': 'dad'},
    'girl': {'preset': 'girl'}, 'teacher': {'preset': 'teacher', 'tape': True, 'extras': ['blush'], 'hair': 'long', 'hairColor': '#8a3f1e', 'top': 'sweater', 'shirt': '#2fa58a', 'shirtDesign': 'collar', 'pants': '#4a3a6a', 'bottom': 'skirt'},
    'baby': {'skin': '#f1c9a5', 'hair': 'bald', 'top': 'tee', 'shirt': '#8fd3ff', 'shirtDesign': 'star', 'pants': '#ffffff', 'shoes': '#8fd3ff', 'extras': ['blush']},
    'lost': {'preset': 'ghost'},
    'cop1': {'preset': 'guard', 'shirtDesign': 'guard:AWAKE', 'accent': '#ffd23f'}, 'cop2': {'preset': 'guard', 'shirtDesign': 'guard:AWAKE', 'accent': '#ffd23f', 'skin': '#e9b98f'},
    'mayor': {'skin': '#cfc3e6', 'top': 'suit', 'shirt': '#3a2470', 'accent': '#f2c230', 'pants': '#1d1636', 'hat': 'top', 'hatColor': '#1d1636', 'bandColor': '#f2c230', 'cape': '#5a2ab0', 'shoes': '#111111', 'expr': 'evil'}},
  'music': [{'at': 'c0', 'mood': 'mystery'}, {'at': 'c22', 'mood': 'funny'}, {'at': 'c36', 'mood': 'mystery'}, {'at': 'c54', 'mood': 'tension'}, {'at': 'c79', 'mood': 'spooky'}, {'at': 'c98', 'mood': 'calm', 'gain': 0}, {'at': 'c111', 'mood': 'mystery', 'gain': .8}, {'at': 'c118', 'mood': 'wonder'}, {'at': 'c125', 'mood': 'calm', 'gain': 0}],
  'shots': shots}
for s in shots:
    if s['set'] == 'lab': s['setOpts'] = {**POWER, **s.get('setOpts', {})}
json.dump(story, open(os.path.join(os.path.dirname(__file__), '..', 'story.json'), 'w'), indent=1)
print(len(shots), 'shots')
