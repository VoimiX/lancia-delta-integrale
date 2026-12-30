import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
from pathlib import Path
import bpy,bmesh,math
P=Path(__file__).parent.resolve()
OUT=P.parent/'build'
OUT.mkdir(exist_ok=True)
def source(txt,start,end):
    return txt[txt.index(start):txt.index(end,txt.index(start))]
# Reuse the exact approved scene and rebuild the grille, rear panel, cabin and transmission.
src=(P/'delta_motion.py').read_text(encoding='utf-8-sig')
bpy.ops.wm.open_mainfile(filepath=str(OUT/'base'/'Delta-Integrale-Martini.blend'))
sc=bpy.context.scene
sc.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
nose='04   /   Nose and grille'
old=bpy.data.collections[nose]
for o in list(old.objects):bpy.data.objects.remove(o,do_unlink=True)
bpy.data.collections.remove(old)
exec(source(src,'from mathutils','P=Path('))
exec(source(src,'def linear','white=material'))
exec(source(src,'def seq','def sideDecal'))
exec(source(src,'def hoodZ',"def bonnet("))
for var in ('white','matte','al','trim','gap','chrome','steel','blk','red','blue','deep','amber','gold','light','rib','lens'):
    globals()[var]=bpy.data.materials[src.split('\n'+var+"=material('")[1].split("'")[0]]
tex={m.name.split(' / ')[-1]:m for m in bpy.data.materials if m.name.startswith('Graphics / ')}
nose_src=source(src,"group('04","def lamp(")
prefix=nose_src[:nose_src.index("block('Headlight backplate'")]
prefix='\n'.join(l for l in prefix.splitlines() if not l.startswith(("block('Front • bumper'","block('Front • rub strip'")))
prefix=prefix.replace("block('Front • valance'","valance=block('Front • valance'")
suffix=nose_src[nose_src.index("for j in range(-22,23)"):]
suffix='\n'.join(l for l in suffix.splitlines() if not l.startswith("block('Intercooler • intake'"))
exec(prefix)
exec((P/'bumper.inc').read_text(encoding='utf-8-sig'))
exec((P/'corners.inc').read_text(encoding='utf-8-sig'))
exec(suffix)
exec((P/'lamps.inc').read_text(encoding='utf-8-sig'))
extras=source(src,"for s in sides:\n    block('Headlight trim'", "group('05")
extras=extras[:extras.index('    # Recessed wraparound indicators')]+'    front_indicator(s)\n'+extras[extras.index('    for y in seq(.581,'):]
exec('\n'.join(l for l in extras.splitlines() if not l.strip().startswith(("block('Headlight trim'","block('Bumper • brake duct'","block('Bumper • corner vent'"))))
collection=bpy.data.collections[nose]
exec(source(src,'    groups={}\n    for o in collection.objects:', 'sc.frame_start=1').replace('    groups={}', 'if True:\n    groups={}'))
sc.frame_set(1)
print('Nose',len(collection.objects))
if (P/'cockpit.inc').exists():
    exec((P/'cockpit.inc').read_text(encoding='utf-8-sig'))
    exec((P/'rear.inc').read_text(encoding='utf-8-sig'))
if 'patina' in sys.argv:
    exec((P/'mouldings.inc').read_text(encoding='utf-8-sig'))
    exec((P/'bonnet.inc').read_text(encoding='utf-8-sig'))
    exec((P/'wear.inc').read_text(encoding='utf-8-sig'))
    exec((P/'join_wings.inc').read_text(encoding='utf-8-sig'))
    exec((P/'mirrors.inc').read_text(encoding='utf-8-sig'))
collection=next(c for c in sc.collection.children if c.name.startswith('Studio'))
if 'release' in sys.argv:
    bpy.ops.object.select_all(action='DESELECT')
    for o in sc.objects:
        if not o.users_collection[0].name.startswith('Studio'):o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(OUT/'Delta-Integrale-Martini.glb'),export_format='GLB',use_selection=True,export_apply=True,export_yup=True,export_cameras=False,export_lights=False,export_extras=True,export_animations=True,export_animation_mode='ACTIONS',export_texcoords=True,export_normals=True,export_materials='EXPORT',export_image_format='AUTO')
    bpy.ops.object.select_all(action='DESELECT')
# Clear optical glass. Actual studio lamps are reflected according to viewing angle.
def crystal(m,ior,rough,clarity):
    nodes=m.node_tree.nodes
    wire=m.node_tree.links.new
    out=nodes.get('Material Output')
    old=nodes.get('Principled BSDF')
    old.location=(-750,-410)
    tran=nodes.new('ShaderNodeBsdfTransparent')
    tran.inputs[0].default_value=(clarity*.98,clarity*.995,clarity,1)
    tran.location=(-290,150)
    gl=nodes.new('ShaderNodeBsdfAnisotropic')
    gl.inputs[0].default_value=(.94,.979,1,1)
    gl.inputs['Roughness'].default_value=rough
    gl.location=(-290,-50)
    fr=nodes.new('ShaderNodeFresnel')
    fr.inputs['IOR'].default_value=ior
    fr.location=(-335,344)
    mix=nodes.new('ShaderNodeMixShader')
    mix.location=(40,111)
    wire(fr.outputs[0],mix.inputs[0]);wire(tran.outputs[0],mix.inputs[1]);wire(gl.outputs[0],mix.inputs[2])
    wire(mix.outputs[0],out.inputs[0])
crystal(cover,1.67,.042,.977)
crystal(ridges,1.79,.084,.886)
exec(source(src,'def aim(','def soft('))
exec(source(src,'def camera(','cameras={'))
macro=camera('06  •  Headlamp detail',(-3.085,-1.118,.833),(-2.04,-.552,.625),78)
camera('07  •  Open grille',(-3.23,-.682,.81),(-2.04,-.048,.584),51)
cams={k:next(o for o in sc.objects if o.type=='CAMERA' and o.name.startswith(i)) for k,i in [('front','01'),('rear','02'),('opened','05'),('lamps','06'),('grille','07')]}
if (P/'cameras.inc').exists():exec((P/'cameras.inc').read_text(encoding='utf-8-sig'))
if 'patina' in sys.argv:
    for ob in sc.objects:
        if ob.type=='LIGHT' and ob.name.startswith(('Dash fill','Footwell bounce')):ob.visible_glossy=False
sc.camera=cams['front']
if 'release' in sys.argv:
    from portable import save_packed
    save_packed(OUT/'Delta-Integrale-Martini.blend')
sc.render.threads_mode='FIXED'
sc.render.threads=6
if 'studies' in sys.argv or 'mirror' in sys.argv:
    cams['seam']=camera('Leading edge',(-3.55,-.176,1.389),(-2.04,0,.715),57)
    cams['noseTop']=camera('Upper reveal',(-2.70,-.83,1.419),(-2.017,-.451,.765),69)
    cams['service']=camera('Bonnet raised',(-3.30,-.421,1.522),(-1.939,0,.731),44)
    cams['joint']=camera('Roof joint',(-.195,-1.048,1.88),(-.202,-.583,1.287),64)
    cams['jointOpen']=camera('Roof open',(-.36,-1.15,1.666),(-.203,-.582,1.285),58)
    cams['jointR']=camera('Roof right',(-.16,1.12,1.78),(-.22,.58,1.287),68)
    cams['sidePod']=camera('Mirror side',(-1.28,-2.14,1.410),(-.551,-.813,.937),109)
    cams['roof']=camera('Roof overview',(-.32,-1.34,2.52),(-.102,-.54,1.285),68)
    cams['pod']=camera('Mirror shell',(-1.30,-1.69,1.173),(-.551,-.813,.937),88)
    cams['mirror']=camera('Mirror view',(.11,-1.057,1.08),(-.467,-.832,.944),54)
    cams['interior']=camera('Inside rear view',(.088,-.335,1.107),(-.189,0,1.176),46)
    cams['wear']=camera('Lower front door',(-.837,-1.924,.598),(-.451,-.795,.408),49)
    cams['podR']=camera('Passenger view',(.033,.977,1.096),(-.453,.843,.946),50)
for k in ['seam','noseTop','service','joint','sidePod','pod','roof','jointOpen','jointR','podR','mirror','interior','wear','lamps','grille','front','rear','opened','tail','corner','cabin','pedals','gearbox']:
    if k not in sys.argv:continue
    sc.frame_set(33 if k in ('opened','pedals','gearbox','jointOpen','service') else 1)
    sc.camera=cams[k]
    for group0 in sc.collection.children:
        if not group0.name.startswith(('Studio','10 ')):
            group0.hide_render=(k=='gearbox')
    sc.cycles.samples=6 if 'test' in sys.argv else (10 if k in ('grille','lamps') else (12 if k in ('front','cabin') else 8))
    sc.render.resolution_x=1920 if k=='front' else 1536
    sc.render.resolution_y=1200 if k in ('front','cabin') else 960
    if k not in ('front','opened') and 'test' in sys.argv:
        sc.render.resolution_x=928;sc.render.resolution_y=580
    sc.render.use_border=k in ('front','opened') and 'test' in sys.argv
    sc.render.use_crop_to_border=sc.render.use_border
    sc.render.border_min_x=.055;sc.render.border_max_x=.34
    sc.render.border_min_y=.216;sc.render.border_max_y=.48
    if 'studies' in sys.argv:
        sc.render.use_border=False
        sc.render.use_crop_to_border=False
        sc.render.resolution_x=1120 if k=='front' else 768
        sc.render.resolution_y=int(sc.render.resolution_x*.625)
        sc.cycles.samples=4
    if 'patina' in sys.argv and 'release' in sys.argv:
        if k in ('joint','wear','mirror','interior'):
            sc.render.resolution_x=1200
            sc.render.resolution_y=750
        if k not in ('front','opened','cabin'):sc.cycles.samples=6
    sc.render.filepath=str(OUT/(('test-' if 'test' in sys.argv else '')+('back' if k=='rear' else k)+'.png'))
    bpy.ops.render.render(write_still=True)
print('Ready')
