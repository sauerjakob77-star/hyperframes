import json,os
f={'pos':[.35,4.6,15.6],'look':[.05,5.95,4],'fov':41}
c={'mom':{'preset':'mom'},'chef':{'preset':'chef'},'girl':{'preset':'girl'},'cop':{'preset':'cop','shirt':'#eef2fa','pants':'#24407a','hatColor':'#24407a','extras':[]},'sam':{'preset':'hero','facemask':False}}
A=lambda x,z,**k:{'at':[x,0,z],'expr':'smile',**k}
json.dump({'title':'cover','fps':30,'width':1080,'height':1920,'style':{'drift':0,'vignette':.1,'masks':True},'cast':c,'shots':[{'c':[0,124],'captions':False,'set':'studio','setOpts':{'color':'#c8232c'},'cast':{'sam':A(0,5.6,expr='shock'),'mom':A(-1.75,3.0),'chef':A(1.75,3.0),'cop':A(-3.4,1.0),'girl':A(3.4,1.0)},'camera':{'raw':{'from':f,'to':f,'S':5},'dof':0}}]},open(os.path.dirname(os.path.abspath(__file__))+'/story.json','w'))
