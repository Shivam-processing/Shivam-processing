import bpy, math, os
from mathutils import Vector
from math import sin,cos,pi
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
# Original, low-poly/voxel game scene. Render geometry in an orthographic camera.
scene.render.engine='BLENDER_WORKBENCH'
sh=scene.display.shading; sh.light='STUDIO'; sh.studiolight_rotate_z=0.6; sh.color_type='MATERIAL'; sh.show_shadows=True; sh.show_cavity=True; sh.cavity_type='BOTH'; sh.curvature_ridge_factor=1.2; sh.curvature_valley_factor=0.8; sh.show_specular_highlight=False; sh.background_type='WORLD'
scene.display.render_aa='8'; scene.world.color=(0.025,0.035,0.07); scene.render.film_transparent=True
scene.render.resolution_x=648; scene.render.resolution_y=410; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGBA'
scene.view_settings.view_transform='Standard'
materials={}
def mat(name, color):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); materials[name]=m; return m
navy=mat('deep basalt',(0.045,0.085,0.16)); slate=mat('slate',(0.105,0.175,0.31)); purple=mat('violet',(0.30,0.24,0.66)); blue=mat('blue',(0.13,0.37,0.67)); cyan=mat('ice cyan',(0.14,0.82,0.92)); mint=mat('mint',(0.24,0.95,0.72)); cream=mat('warm cream',(1.0,0.89,0.68)); orange=mat('orange',(1.0,0.62,0.25)); darkorange=mat('amber',(0.79,0.35,0.12)); pink=mat('pink',(1,0.42,0.45)); eyes=mat('eyes',(0.025,0.045,0.09)); white=mat('snow',(0.95,0.99,1)); dark=mat('dark teal',(0.025,0.12,0.20)); yellow=mat('sun',(1.0,0.76,0.17)); off=mat('inactive',(0.12,0.20,0.28)); lilac=mat('lilac',(0.63,0.49,0.96))
def box(name,loc,dim,material,parent=None,bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.name=name; o.dimensions=dim; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.location=loc; o.data.materials.append(material)
    if parent: o.parent=parent
    if bevel:
        m=o.modifiers.new('edge glint','BEVEL'); m.width=bevel; m.segments=1
        m=o.modifiers.new('normals','WEIGHTED_NORMAL')
    return o

def empty(name):
    o=bpy.data.objects.new(name,None); scene.collection.objects.link(o); return o

def platform(x,y,theme):
    box('floating foundation',(x,y,-0.65),(2.36,2.18,0.46),navy,bevel=.06)
    box('rock middle',(x,y,-0.39),(2.61,2.43,.25),slate,bevel=.05)
    box('tile cap',(x,y,-0.16),(2.78,2.60,.22),theme,bevel=.045)
    for a in range(5):
        for b in range(5):
            box('surface tile',(x+(a-2)*.52,y+(b-2)*.48,-.026),(.49,.45,.045),theme if (a+b)%3 else slate)
    for side in [-1,1]:
        for a in range(4):
            box('edge lights',(x+(a-1.5)*.63,y+side*1.18,-.37),(.36,.035,.06),cyan if theme==blue else lilac if theme==purple else mint)
    # Chunky blocks on lower surface create a carved voxel silhouette.
    for a,b,d in [(-.73,.45,.22),(.68,.28,.40),(.08,-.50,.25)]:
        box('hanging voxel',(x+a,y+b,-.99),(.36,.43,d),slate)
for x,theme in [(-3.1,blue),(0,purple),(3.1,blue)]: platform(x,0,theme)
# narrow connector spans; clear gaps in the three floating islands
for x in [-1.55,1.55]:
    for b in range(3): box('bridge stepping stone',(x,-.77+b*.29,-.12),(.39,.25,.13),slate)
# Each environment has a distinct task prop behind the walking path.
# Coding station: classic voxel terminal with a glowing screen, keyboard and cursor.
box('terminal stand',(-3.1,.75,.33),(.86,.53,.59),navy,bevel=.045)
box('terminal case',(-3.1,.73,1.05),(1.14,.65,.83),slate,bevel=.045)
box('terminal screen',(-3.1,.391,1.07),(.94,.022,.61),dark)
for i,(w,col) in enumerate([(.32,cyan),(.61,mint),(.42,cyan),(.31,lilac)]):
    box('terminal text',(-3.48+w/2,.372,1.27-i*.135),(w,.028,.052),col)
cursor=box('cursor',(-2.98,.369,.86),(.075,.032,.07),mint)
box('keyboard',(-3.1,.21,.24),(.94,.40,.11),slate,bevel=.025)
for i in range(6):
    for j in range(2): box('key',(-3.46+i*.14,.10+j*.14,.314),(.095,.095,.032),cyan if i==0 else navy)
# Test station: a QA monolith and three check lights.
box('test panel base',(0,.77,.25),(1.05,.58,.45),navy,bevel=.035)
box('test panel',(0,.77,.94),(1.1,.48,1.1),slate,bevel=.045)
box('test inset',(0,.519,.94),(.91,.025,.91),dark)
checks=[]
for i in range(3):
    z=1.22-.27*i
    checks.append(box('check led',(-.29,.498,z),(.17,.03,.14),off))
    box('check row',(.14,.498,z),(.50,.028,.052),lilac)
# Shipping station: a tall, faceted golden repository milestone beacon.
base=box('beacon base',(3.1,.77,.22),(.98,.86,.43),navy,bevel=.03)
box('beacon post',(3.1,.77,.65),(.25,.27,.67),slate)
beacon=empty('milestone beacon'); beacon.location=(3.1,.77,1.35)
for angle in [0,pi/2]:
    o=box('diamond beacon',(0,0,0),(.58,.58,.58),yellow,beacon,bevel=.10);o.rotation_euler=(0,pi/4,angle+pi/4)
box('beacon center',(0,0,0),(.23,.23,.89),cream,beacon)
# Stylized companion: fully geometric orange cube cat, animated footfalls and tail.
cat=empty('CAT'); cat.scale=(1.45,1.45,1.45); feline=empty('body pivot'); feline.parent=cat
box('body',(0,.05,.43),(.52,.60,.48),orange,feline,bevel=.018)
box('bib',(0,-.252,.39),(.30,.04,.31),cream,feline)
box('head',(0,-.10,.89),(.76,.50,.55),orange,feline,bevel=.022)
box('muzzle',(0,-.376,.77),(.52,.055,.20),cream,feline,bevel=.018)
for side in [-1,1]:
    box('ear base',(side*.265,-.10,1.18),(.23,.30,.19),darkorange,feline)
    box('ear tip',(side*.265,-.10,1.30),(.12,.23,.09),orange,feline)
    box('inner ear',(side*.265,-.259,1.18),(.115,.021,.105),pink,feline)
    e=box('eye',(side*.195,-.372,.96),(.095,.03,.115),eyes,feline)
    box('eye shine',(side*.195-.018,-.390,.991),(.031,.012,.037),white,feline)
    box('cheek',(side*.265,-.392,.794),(.095,.016,.047),pink,feline)
    box('stripe',(side*.373,-.04,.975),(.023,.16,.085),darkorange,feline)
    box('forehead stripe',(side*.103,-.372,1.10),(.064,.026,.065),darkorange,feline)
box('nose',(0,-.411,.817),(.072,.025,.052),pink,feline)
box('mouth',(0,-.409,.762),(.044,.02,.024),darkorange,feline)
feet=[]
for i,x in enumerate([-.14,.14]):
    for j,y in enumerate([-.15,.21]):
        pivot=empty('paw'); pivot.parent=feline;pivot.location=(x,y,.22); feet.append(pivot)
        box('leg',(0,0,-.067),(.167,.19,.22),orange,pivot)
        box('paw',(0,-.028,-.16),(.19,.23,.11),cream,pivot)
tail=empty('tail hinge');tail.parent=feline;tail.location=(0,.32,.43)
for loc,dim,color in [((0,.13,.02),(.16,.28,.15),darkorange),((0,.25,.13),(.16,.17,.33),orange),((0,.25,.36),(.16,.16,.17),cream)]:box('tail segment',loc,dim,color,tail)
# Little orbiting particles are true geometry too.
particles=[]
for i in range(6):
    o=box('pixel particle',(0,0,0),(.085,.085,.085),[cyan,lilac,mint,yellow][i%4]); particles.append(o)
# A few distant floating rocks add depth, independent from mission islands.
for x,y,z,s in [(-4.1,2.6,.2,.38),(-1.8,2.3,-.25,.3),(1.5,2.8,.15,.44),(4.4,2.3,-.28,.4),(-4.3,-1.7,-1.0,.39),(4.01,-1.6,-1.03,.25)]:
    o=box('distant voxel',(x,y,z),(s,s,s),slate,bevel=.035);o.rotation_euler[2]=.4
# Camera looks slightly from the right, so the player route remains readable.
bpy.ops.object.camera_add(location=(6.3,-17.0,10.0)); camera=bpy.context.object; target=Vector((0,0,-.02)); camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.type='ORTHO';camera.data.ortho_scale=11.35;scene.camera=camera
out=os.path.join(os.path.dirname(os.path.realpath(__file__)),'frames');os.makedirs(out,exist_ok=True)
N=48
# Seamless six-second quest loop: code -> test -> ship -> walk back.
def state(frame):
    t=frame/N; f=t*2; forward=f<1; travel=f if forward else 2-f
    # Smooth start/end; a deliberate pause around each checkpoint.
    x=-3.10+6.20*(.5-.5*cos(pi*travel))
    speed=abs(sin(pi*travel)); step=sin(2*pi*t*9)
    cat.location=(x,-.76,.02+(.09*abs(step)*speed)+.34*max(0,1-abs(abs(x)-1.55)/.39)**1.5)
    cat.rotation_euler[2]=(.26 if forward else -.26)
    for i,p in enumerate(feet):
        p.rotation_euler[0]=.32*step*speed*(1 if i in (0,3) else -1)
    tail.rotation_euler[0]=.14*sin(2*pi*t*3); tail.rotation_euler[1]=.17*sin(2*pi*t*3)
    cursor.hide_render=(int(t*12)%2==1)
    for i,led in enumerate(checks):led.data.materials[0]=mint if x>-.55+i*.20 else off
    beacon.rotation_euler[2]=2*pi*t; beacon.location.z=1.36+.12*sin(2*pi*t*3)
    for i,o in enumerate(particles):
        a=t*2*pi+i*2*pi/6; o.location=(3.1+.73*cos(a),.77+.73*sin(a),1.38+.32*sin(a*2));o.hide_render=x<1.6
    return x
if '--' in __import__('sys').argv and 'preview' in __import__('sys').argv:
    state(12);scene.render.filepath=os.path.join(out,'preview.png');bpy.ops.render.render(write_still=True)
else:
    for frame in range(N):
        state(frame);scene.render.filepath=os.path.join(out,f'{frame:03d}.png');bpy.ops.render.render(write_still=True)
