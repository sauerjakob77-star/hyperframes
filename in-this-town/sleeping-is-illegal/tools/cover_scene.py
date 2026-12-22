import json,os
f={'pos':[.9,4.5,13.6],'look':[.05,4.95,4],'fov':32}
json.dump({'title':'cover','fps':30,'width':1080,'height':1920,'style':{'drift':0,'vignette':.1},'cast':{'sam':{'preset':'hero'}},'shots':[{'c':[0,128],'captions':False,'set':'studio','setOpts':{'color':'#3a1f9e'},'cast':{'sam':{'at':[0,0,4],'expr':'asleep','do':[{'do':'pose','at':0,'dur':9,'pose':{'neck':[-.06,0,.16]}}]}},'camera':{'raw':{'from':f,'to':f,'S':3},'dof':0}}]},open(os.path.dirname(os.path.abspath(__file__))+'/story.json','w'))
