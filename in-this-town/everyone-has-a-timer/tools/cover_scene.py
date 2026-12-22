import json,os
f={'pos':[.9,4.7,14.6],'look':[.05,5.7,4],'fov':34}
json.dump({'title':'cover','fps':30,'width':1080,'height':1920,'style':{'drift':0,'vignette':.1},'cast':{'sam':{'preset':'hero','keynecklace':True}},'shots':[{'c':[0,133],'captions':False,'set':'studio','setOpts':{'color':'#4a1d8f'},'cast':{'sam':{'at':[0,0,4],'expr':'shock','timer':{'v':3,'rate':0},'do':[{'eyes':'up','at':0}]}},'camera':{'raw':{'from':f,'to':f,'S':3},'dof':0}}]},open(os.path.dirname(os.path.abspath(__file__))+'/story.json','w'))
