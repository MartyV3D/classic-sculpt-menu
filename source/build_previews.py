# SPDX-License-Identifier: GPL-3.0-or-later
# Classic Sculpt Menu | seven original preview glyphs, December 2026
# Run with Blender 5.3 in an empty session:
# blender -b --factory-startup --python build_previews.py -- <output_directory>
# The new scene is kept separate from existing scenes.
import bpy, math, sys, struct
from pathlib import Path
from math import sin,cos,pi,sqrt
wd=Path(sys.argv[sys.argv.index('--')+1]).resolve() if '--' in sys.argv else Path(__file__).resolve().parent/'rendered'
wd.mkdir(exist_ok=True,parents=True)
sc=bpy.data.scenes.new("Classic Sculpt | glyphs")
bpy.context.window.scene=sc
sc.render.engine='CYCLES'
sc.cycles.samples=24
sc.cycles.use_denoising=False
sc.cycles.max_bounces=0
sc.cycles.filter_width=1.1
sc.render.film_transparent=True
sc.view_settings.view_transform='Standard'
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.render.resolution_percentage=100
sc.render.use_file_extension=True
camdata=bpy.data.cameras.new('Icon camera')
cam=bpy.data.objects.new('Icon camera',camdata)
sc.collection.objects.link(cam)
sc.camera=cam
camdata.type='ORTHO'
camdata.clip_end=10000
colors={}
def material(c):
    if c not in colors:
        mat=bpy.data.materials.new('Ink '+str(c))
        if mat.node_tree is None: mat.use_nodes=True
        nt=mat.node_tree
        nt.nodes.clear()
        e=nt.nodes.new("ShaderNodeEmission")
        from mathutils import Color
        rgba=tuple(Color(tuple(v/255 for v in c)).from_srgb_to_scene_linear())+(1.0,)
        e.inputs[0].default_value=rgba
        mat.diffuse_color=rgba
        nt.links.new(e.outputs[0],nt.nodes.new("ShaderNodeOutputMaterial").inputs[0])
        colors[c]=mat
    return colors[c]
def mesh(name,verts,faces,cols):
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    idx={}
    for p,c in zip(data.polygons,cols):
        if c not in idx:
            idx[c]=len(idx)
            data.materials.append(material(c))
        p.material_index=idx[c]
    data.update()
    ob=bpy.data.objects.new(name,data)
    sc.collection.objects.link(ob)
    return ob
def render(x,y,width,height,px,py,file):
    cam.location=(x,y,500)
    camdata.ortho_scale=max(width,height)
    sc.render.resolution_x=px
    sc.render.resolution_y=py
    sc.render.filepath=str(file)
    bpy.ops.render.render(write_still=True,scene=sc.name)

# All icon silhouettes are planar meshes in a 256-unit square.
white=(229,229,229)
gray=(155,155,155)
mint=(117,255,175)
gold=(255,226,100)
coral=(255,118,83)
def arc(x,y,r,start,end,n=48):
    return [(x+cos(t)*r,y+sin(t)*r) for t in (math.radians(start+(end-start)*i/n) for i in range(n+1))]
def bez(start,*controls):
    out=[start]
    for c in controls:
        if len(c)==2:
            out.append(c)
            continue
        a,b,d=out[-1],c[:2],c[2:4]
        e=c[4:]
        for j in range(1,21):
            t=j/20
            u=1-t
            out.append(tuple(u*u*u*a[i]+3*u*u*t*b[i]+3*u*t*t*d[i]+t*t*t*e[i] for i in range(2)))
    return out
def begin():
    global v,f,inks,level
    v,f,inks,level=[],[],[],0
def shape(c,pts):
    global level
    level+=.02
    flat=[]
    for p in pts:
        if not flat or math.dist(flat[-1],p)>.001: flat.append(p)
    if math.dist(flat[0],flat[-1])<.001:flat.pop()
    start=len(v)
    v.extend((x,y,level) for x,y in flat)
    f.append(tuple(range(start,len(v))))
    inks.append(c)
def circle(c,x,y,r):
    shape(c,arc(x,y,r,0,360,64))
def line(c,a,b,width):
    t=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
    shape(c,arc(*a,width/2,t+90,t+270,14)+arc(*b,width/2,t-90,t+90,14))
def capsule(c,x,y,w,h,r):
    shape(c,arc(x+w-r,y+r,r,-90,0,12)+arc(x+w-r,y+h-r,r,0,90,12)+arc(x+r,y+h-r,r,90,180,12)+arc(x+r,y+r,r,180,270,12))
def rot(x,y,deg,pts):
    t=math.radians(deg)
    return [(x+cos(t)*a-sin(t)*b,y+sin(t)*a+cos(t)*b) for a,b in pts]
def crayon():
    # Faceted stick, paper band and a broken wax line.
    r=lambda pts:rot(52,85,42,pts)
    shape(white,r([(0,-5),(31,-22),(31,22),(0,5)]))
    shape(white,r([(38,-24),(127,-24),(127,24),(38,24)]))
    shape(white,r([(134,-24),(149,-24)]+arc(149,-14,10,-90,0)+arc(149,14,10,0,90)+[(134,24)]))
    shape(mint,bez((38,68),(81,61,97,96,129,89),(143,84),(117,71),(156,76),(181,67),(120,53,88,31,51,48),(94,61),(49,57)))
    line(mint,(136,48),(187,58),5)
def roller():
    # Roller sleeve, offset crank and a freshly rolled band.
    capsule(white,57,164,128,45,11)
    line(white,(195,186),(205,186),9)
    line(white,(205,186),(205,141),9)
    line(white,(205,141),(121,115),9)
    line(white,(121,115),(121,91),9)
    capsule(white,107,39,28,62,11)
    shape(mint,[(66,156),(176,156),(176,146),(105,123),(105,110),(99,104),(99,80),(90,86),(86,72),(81,79),(76,66),(71,80),(66,75)])
    shape(mint,[(143,113),(176,123),(176,73),(171,78),(166,69),(163,79),(158,63),(153,80),(149,74),(143,81)])
def wet():
    # Wide paint-loaded brush with two drops.
    r=lambda pts:rot(116,116, -33,pts)
    shape(white,r(bez((-44,30),(-44,52),(-43,67,-16,56,-14,78),(-12,103),(-11,122,11,122,12,103),(14,78),(16,56,43,67,44,52),(44,30))))
    shape(white,r([(-44,23),(44,23),(44,8),(-44,8)]))
    shape(mint,r(bez((-44,1),(44,1),(44,-37),(21,-26,1,-57,-44,-41))))
    shape(mint,bez((67,112),(63,100,66,79,61,67),(54,50,80,48,76,68),(73,83,74,96,80,111)))
    shape(mint,bez((94,97),(92,91,92,76,95,66),(108,39,77,39,82,60),(86,76,81,91,79,94)))
    circle(mint,68,42,6)
def spray():
    # Airbrush and dispersed droplets.
    shape(white,rot(121,132,34,bez((0,-13),(16,-19),(16,19),(0,13))))
    shape(white,rot(121,132,34,bez((24,-22),(54,-22),(116,-14,116,14,54,22),(24,22))))
    line(white,(155,143),(177,67),20)
    line(white,(147,174),(142,192),9)
    line(white,(131,188),(150,201),10)
    for x,y,r in [(112,124,5),(100,122,6),(108,109,4),(86,113,6),(90,97,7),(72,105,4),(108,87,6),(56,106,5),(68,86,8),(48,89,6),(88,74,5),(48,65,8),(67,59,5),(84,51,8),(108,66,4),(105,43,4)]:
        circle(mint,x,y,r)
def grab2d():
    # Rounded quadrants and an XY move cross.
    for i in range(4):
        shape(gray,rot(128,128,i*90,arc(0,0,81,19,71)+[(45,37),(45,18),(18,18),(18,45),(37,45)]))
    for i in range(4):
        shape(gold,rot(128,128,i*90,[(0,-10),(52,-10),(52,-29),(88,0),(52,29),(52,10),(0,10)]))
def smooth():
    # Ridged lower surface, smooth cap and a sweeping edge.
    shape(coral,arc(128,128,83,12,156)+bez((52,161),(94,110,155,190,209,145))[1:])
    shape(gray,bez((46,127),(63,88,77,116,94,105),(120,83,130,137,149,111),(175,79,177,142,211,130))+arc(128,128,83,1,-179)[1:])
    shape(coral,bez((49,151),(95,101,160,184,211,137),(159,168,86,86,49,151)))
def blur():
    # Color softening. A solid color patch breaks up toward the right.
    shape(gray,arc(128,128,82,80,280)+bez((142,47),(37,77,37,177,142,209))[1:])
    shape(mint,bez((148,189),(52,175,52,81,148,67)))
    for x,yy,rr in [(163,[82,105,128,151,174],10),(184,[94,117,140,163],8),(201,[106,129,152],6),(216,[117,140],4)]:
        for y in yy:circle(mint,x,y,rr)
icons=[('Crayon','crayon',crayon),('Paint Roller','paint_roller',roller),('Wet Paint','wet_paint',wet),('Spray','spray',spray),('Grab 2D','grab_2d',grab2d),('Surface Smooth','surface_smooth',smooth),('Scene Project','scene_project',blur)]
obs=[]
for i,(label,slug,build) in enumerate(icons):
    begin()
    build()
    ob=mesh(label,v,f,inks)
    ob.location=((i%4)*272+(136 if i>3 else 0),322 if i<4 else 0,0)
    obs.append(ob)
    if '--sheet-only' not in sys.argv:
        render(ob.location.x+128,ob.location.y+128,256,256,256,256,wd/(slug+'.png'))
def labeltext(text,x,y,size,c):
    curve=bpy.data.curves.new(text,'FONT')
    curve.body=text
    curve.align_x='CENTER'
    curve.align_y='CENTER'
    curve.size=size
    curve.materials.append(material(c))
    ob=bpy.data.objects.new(text,curve)
    ob.location=(x,y,1)
    sc.collection.objects.link(ob)
    ob['guide']=True
    return ob
guides=[]
for i,(label,slug,_) in enumerate(icons):
    ob=obs[i]
    guides.append(labeltext(label,ob.location.x+128,ob.location.y-13,28,white))
guides.append(mesh('Preview background',[(-150,-150,-1),(1200,-150,-1),(1200,750,-1),(-150,750,-1)],[(0,1,2,3)],[(46,46,46)]))
render(536,271,1136,666,1136,666,wd/'overview.png')
if '--sheet-only' not in sys.argv:
    sc.world=bpy.data.worlds.new("Neutral")
    sc.world.color=(0.026,)*3
    for ob in guides:ob.hide_select=True
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.region_3d.view_camera_zoom=8
            area.spaces.active.shading.color_type='MATERIAL'
            area.spaces.active.shading.light='FLAT'
            area.spaces.active.overlay.show_overlays=False
            area.spaces.active.clip_end=4000
    sc.render.filepath='//overview.png'
    bpy.ops.wm.save_as_mainfile(filepath=str(wd/'Classic_Sculpt_Previews.blend'),compress=True)

