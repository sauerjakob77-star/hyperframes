"""Square profile-picture shots of Sam (render: render.mjs preview <dir> --times ... --scale 2 --frames)."""
import json, os
def sam(e, **k): return {'sam': {'at': [0, 0, 4], 'expr': e, 'blink': False, 'eyes': None, **k}}
def cam(x, z0=4, y=4.72, dof=0):
    f = {'pos': [x, y - .15, z0 + 6.6], 'look': [0, y, z0], 'fov': 21.5}
    return {'raw': {'from': f, 'to': f, 'S': 3}, 'dof': dof}
shots = [
 {'c': [0, 1], 'set': 'studio', 'setOpts': {'color': '#5a2ab0'}, 'cast': sam('shock'), 'camera': cam(1.0)},
 {'c': [2, 2], 'set': 'suburb', 'cast': {'sam': {'at': [0, .3, 3.6], 'expr': 'grin', 'blink': False}}, 'extras': {'walkers': 0}, 'camera': cam(-1.5, 3.6, 5.02, .8)},
 {'c': [3, 4], 'set': 'studio', 'setOpts': {'color': '#ffb21f'}, 'cast': sam('smirk'), 'camera': cam(-1.4)},
 {'c': [5, 128], 'set': 'suburb', 'mood': 'night', 'cast': {'sam': {'at': [0, .3, 3.6], 'expr': 'surprised', 'blink': False}}, 'extras': {'walkers': 0}, 'camera': cam(1.3, 3.6, 5.02, .8)}]
for s in shots: s['captions'] = False
json.dump({'title': 'profile', 'fps': 30, 'width': 720, 'height': 720, 'style': {'drift': 0, 'vignette': .12}, 'cast': {'sam': {'preset': 'hero'}}, 'shots': shots}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'story.json'), 'w'), indent=1)
