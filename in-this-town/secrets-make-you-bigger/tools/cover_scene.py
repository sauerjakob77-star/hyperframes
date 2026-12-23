import json,os
f={'pos':[.6,5.0,24],'look':[0,7.0,0],'fov':44}
c={'sam':{'preset':'hero'}}
p=[{'type':'house','at':[0,-2.0,-.3],'scale':.62},{'type':'rubble','at':[0,3.0,-.3],'r':2.2,'at0':-.42,'n':46,'size':.85,'v':.62,'dust':False,'colors':['#b5482f','#ffe9c9','#ffffff'],'floor':-60}]
json.dump({'title':'cover','fps':30,'width':1080,'height':1920,'style':{'drift':0,'vignette':.1},'cast':c,'shots':[{'c':[0,113],'captions':False,'set':'studio','setOpts':{'color':'#ff8412'},'cast':{'sam':{'at':[0,-2.7,-.4],'scale':2.0,'expr':'shock','bird':{'on':'shoulder','scale':.5},'do':[{'do':'pose','at':-1,'dur':9,'pose':{'aR':[-.3,0,-2.35],'aL':[-.3,0,2.35]}}]}},'props':p,'camera':{'raw':{'from':f,'to':f,'S':9},'dof':0}}]},open(os.path.dirname(os.path.abspath(__file__))+'/story.json','w'))
