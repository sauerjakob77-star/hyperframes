import json, os
f = {'pos': [.5, 4.6, 25], 'look': [0, 6.3, 0], 'fov': 44}
c = {'sam': {'preset': 'hero'}}
p = [{'type': 'dragon', 'at': [0, -4.6, -3], 'scale': 1.22, 'open0': 1, 'arms': 'up', 'flap': 0, 'bob': 0},
     {'type': 'sticks', 'at': [-3.9, 0, 3.5], 'n': 1, 'w': 1, 'd': 1, 'k': 1.15, 'cheer': True, 'jump': 0, 'seed': 3},
     {'type': 'sticks', 'at': [4.1, 0, 3.5], 'n': 1, 'w': 1, 'd': 1, 'k': 1.15, 'cheer': True, 'jump': 0, 'seed': 11}]
json.dump({'title': 'cover', 'fps': 30, 'width': 1080, 'height': 1920, 'style': {'drift': 0, 'vignette': .1}, 'cast': c, 'shots': [{'c': [0, 125], 'captions': False, 'set': 'studio', 'setOpts': {'color': '#34c24a'}, 'cast': {'sam': {'at': [0, -3.1, 7.5], 'scale': 1.0, 'expr': 'shock', 'do': [{'do': 'pose', 'at': -1, 'dur': 9, 'pose': {'aR': [-2.9, 0, -.25], 'aL': [-2.9, 0, .25]}}]}}, 'props': p, 'camera': {'raw': {'from': f, 'to': f, 'S': 9}, 'dof': 0}}]}, open(os.path.dirname(os.path.abspath(__file__)) + '/story.json', 'w'))
