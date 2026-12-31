# blender -b --python view.py -- out.png tile spec.json ; spec: [{label, parts:[{npz,frame,color}], cam:[az,el,dist,x,y,z]}]
import bpy,json,sys,numpy as np,math,os
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:];out,tile,cols=a[0],int(a[1]),int(a[2]);spec=json.load(open(a[3]));bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH';s=sc.display.shading;s.light='STUDIO';s.color_type='OBJECT';s.show_cavity=True;s.cavity_type='BOTH';s.show_shadows=False;sc.render.resolution_x=sc.render.resolution_y=tile;sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');sc.world=w;w.color=(.012,.012,.012);cd=bpy.data.cameras.new('c');cd.lens=75;cam=bpy.data.objects.new('c',cd);sc.collection.objects.link(cam);sc.camera=cam;ims=[];tmp=[]
for k,e in enumerate(spec):
    obs=[]
    for p in e['parts']:
        V=np.load(p['v'],mmap_mode='r')
        V=np.array(V[p['f']] if V.ndim==3 else V);F=np.load(p['t']);me=bpy.data.meshes.new('m');me.from_pydata(V.tolist(),[],F.tolist());me.shade_smooth();o=bpy.data.objects.new('o',me);sc.collection.objects.link(o);o.color=p['c']+[1];obs.append(o)
    az,el,d,x,y,z=e['cam'];az,el=math.radians(az),math.radians(el);tg=Vector((x,y,z));dr=Vector((math.sin(az)*math.cos(el),math.sin(el),math.cos(az)*math.cos(el)));cam.location=tg+dr*d
    zz=dr.normalized();xx=Vector((0,1,0)).cross(zz).normalized();yy=zz.cross(xx);from mathutils import Matrix;cam.rotation_euler=Matrix((xx,yy,zz)).transposed().to_euler()
    f=out+'.%d.png'%k;sc.render.filepath=f;bpy.ops.render.render(write_still=True);im=bpy.data.images.load(f);q=np.array(im.pixels[:],'f4').reshape(tile,tile,4)[::-1];ims.append(q.copy());bpy.data.images.remove(im);tmp.append(f)
    for o in obs:m_=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(m_)
rw=-(-len(ims)//cols);C=np.zeros((rw*tile,cols*tile,4),'f4');C[...,3]=1
for k,q in enumerate(ims):C[k//cols*tile:(k//cols+1)*tile,k%cols*tile:(k%cols+1)*tile]=q
im=bpy.data.images.new('s',cols*tile,rw*tile);im.pixels=C[::-1].ravel().tolist();im.filepath_raw=out;im.file_format='PNG';im.save()
[os.remove(f) for f in tmp if os.path.exists(f)]
