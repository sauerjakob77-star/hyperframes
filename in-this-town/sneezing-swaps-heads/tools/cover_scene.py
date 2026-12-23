import json, os
f = {'pos': [.4, 4.6, 25], 'look': [0, 6.0, 0], 'fov': 44}
S = {'preset': 'hero'}
p = [{'type': 'hen', 'at': [2.3, 0, 5.4], 'yaw': -14, 'scale': 1.95, 'heads': [[0, S, 'shock']], 'flap': .8, 'hk': 1.0}]
json.dump({'title': 'cover', 'fps': 30, 'width': 1080, 'height': 1920, 'style': {'drift': 0, 'vignette': .1}, 'cast': {'sam': S}, 'shots': [{'c': [0, 112], 'captions': False, 'set': 'studio', 'setOpts': {'color': '#ff5fa2'}, 'cast': {'sam': {'at': [-2.15, 0, 4.6], 'face': 14, 'scale': 1.12, 'expr': 'shock', 'heads': [[0, 'hen']], 'do': [{'do': 'pose', 'at': -1, 'dur': 9, 'pose': {'aR': [-.3, 0, -.12], 'aL': [-.3, 0, .12]}}]}}, 'props': p, 'camera': {'raw': {'from': f, 'to': f, 'S': 9}, 'dof': 0}}]}, open(os.path.dirname(os.path.abspath(__file__)) + '/story.json', 'w'))
