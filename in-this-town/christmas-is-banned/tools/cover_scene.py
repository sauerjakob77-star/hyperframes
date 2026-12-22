import json,os
f={'pos':[.9,4.5,13.8],'look':[.05,5.1,4],'fov':32}
json.dump({'title':'cover','fps':30,'width':1080,'height':1920,'style':{'drift':0,'vignette':.1},'cast':{'sam':{'preset':'hero','scarf':'#e0202a','hat':'santa','hatColor':'#e0202a'}},'shots':[{'c':[0,108],'captions':False,'set':'studio','setOpts':{'color':'#0f5a38'},'cast':{'sam':{'at':[0,0,4],'expr':'cry','do':[{'do':'pose','at':0,'dur':9,'pose':{'neck':[-.04,0,.1]}}]}},'camera':{'raw':{'from':f,'to':f,'S':3},'dof':0}}]},open(os.path.dirname(os.path.abspath(__file__))+'/story.json','w'))
