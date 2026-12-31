# our body's measurements (cm) -> T-shirt and shorts sewing patterns from GarmentCode (MIT). Saves panels.json: 2D edges, 3D placement, stitches
import sys,json,yaml,copy;S=sys.argv[1];sys.path.insert(0,S)
import types
for m in('cairosvg','matplotlib.pyplot'):
    try:__import__(m)
    except Exception:sys.modules[m]=types.ModuleType(m)
import os;os.chdir(S)
from assets.garment_programs.meta_garment import MetaGarment
from assets.bodies.body_params import BodyParameters
b=BodyParameters('./assets/bodies/mean_male.yaml')
M=dict(height=175,head_l=26.0,bust=94.0,back_width=46.0,waist=74.5,waist_back_width=35.5,hips=87.0,hip_back_width=45.0,leg_circ=52.5,waist_line=43.5,hips_line=21.5,shoulder_w=37.0,shoulder_incl=22.0,neck_w=12.6,armscye_depth=13.0,arm_pose_angle=52,crotch_hip_diff=8.5,bust_line=20.,vert_bust_line=17.,bum_points=16.,bust_points=17.)
for k,v in M.items():b.params[k]=v
b.eval_dependencies()
D=yaml.safe_load(open('./assets/design_params/t-shirt.yaml'))['design'];out={}
def go(name,f):
    d=copy.deepcopy(D);f(d);g=MetaGarment(name,b,d);p=g.assembly();print(name,'self-intersecting',g.is_self_intersecting());out[name]=p.pattern;print({k:(len(v['vertices']),len(v['edges'])) for k,v in p.pattern['panels'].items()},len(p.pattern['stitches']));return p
def tee(d):
    d['shirt']['length']['v']=1.27;d['shirt']['width']['v']=1.10;d['shirt']['flare']['v']=.98;d['sleeve']['length']['v']=.30;d['sleeve']['connecting_width']['v']=.2;d['sleeve']['sleeve_angle']['v']=20;d['collar']['width']['v']=.1;d['collar']['fc_depth']['v']=.27
def pants(d):
    d['meta']['upper']['v']=None;d['meta']['bottom']['v']='Pants';d['meta']['wb']['v']='StraightWB';d['pants']['length']['v']=.40;d['pants']['width']['v']=1.;d['pants']['flare']['v']=1.05;d['pants']['rise']['v']=.85;d['waistband']['width']['v']=.15
go('Tee',tee);go('Shorts',pants)
json.dump(out,open(sys.argv[2],'w'),default=float)
