import json,os
f={'pos':[.3,4.6,16],'look':[.05,5.95,4],'fov':41}
c={'mom':{'preset':'mom','skin':'#eab98e'},'sam':{'preset':'hero'}}
json.dump({'title':'cover','fps':30,'width':1080,'height':1920,'style':{'drift':0,'vignette':.1,'townshoes':{'color':'#7a35e8','sole':'#f5c22b'}},'cast':c,'shots':[{'c':[0,125],'captions':False,'set':'studio','setOpts':{'color':'#0c8f4e'},'cast':{'sam':{'at':[-1.05,0,5.2],'expr':'shock','do':[{'eyes':'right','at':0}]},'mom':{'at':[1.7,3.75,2.2],'scale':.62,'expr':'shock','flip':166,'do':[{'do':'dangle','at':0,'dur':9}]}},'props':[],'camera':{'raw':{'from':f,'to':f,'S':5},'dof':0}}]},open(os.path.dirname(os.path.abspath(__file__))+'/story.json','w'))
