import sys,json;sys.path.insert(0,'v23');from hand3 import *
r=.0145;res={};y0,z0=.808,.0915
for name,xe in dict(v1=.322,v2=.316).items():
    sh=[0,round(.812-y0,4),round(.0805-z0,4)];A_=[]
    for side in(0,1):
        sg=1-2*side;H=build(side);c=np.array([.26*sg,y0,z0]);print(name,'side',side);A_.append([x.round(1).tolist() for x in grasp3(H,rod(c,[1,0,0],r),plane([-sg,0,0],[xe*sg,0,0]),verbose=True)])
    res[name]=dict(a=A_,s=[sh,sh])
json.dump(res,open(sys.argv[1],'w'))
