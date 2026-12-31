import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
from pathlib import Path
P=Path(__file__).resolve().parent
import bpy
from mathutils import Vector
folder=P.parent/('build' if 'rebuilt' in sys.argv else 'model')
reports=P.parent/'build'/'previews'
reports.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(folder/'Delta-Integrale-Martini.blend'))
scene=bpy.context.scene
# Keep the local project path out of published PNG metadata.
scene.render.use_stamp_filename=False
scene.render.threads_mode='FIXED'
scene.render.threads=6
scene.render.resolution_percentage=100
large='full' in sys.argv
scene.render.use_border=False
scene.render.use_crop_to_border=False
scene.render.resolution_x=1440 if large else 896
scene.render.resolution_y=900 if large else 560
cam=scene.camera
cam.data.clip_start=.014
views={
  'pod':((-1.30,-1.69,1.173),(-.551,-.813,.937),88,1),
  'sidePod':((-.64,-1.6,1.04),(-.56,-.814,.948),75,1),
  'driver':((.09,-1.08,1.08),(-.467,-.832,.944),54,1),
  'passenger':((.09,1.08,1.08),(-.467,.832,.944),54,1),
  'mounted':((-1.543,-2.729,1.87),(-.464,-.792,.957),81,1),
  'profile':((-.492,-4.238,.948),(-.552,-.804,.948),220,1),
  'mirrorBehind':((-.694,-.345,1.339),(-.239,0,1.215),54,1),
  'mirrorProfile':((-.315,-.43,1.185),(-.207,0,1.219),39,1),
  'mirrorFace':((.088,-.335,1.107),(-.189,0,1.176),46,1),
  'mirrorRoof':((-.606,-.236,1.48),(-.292,.002,1.255),46,1),
  'bumper':((-2.943,-.973,.561),(-2.011,-.562,.403),60,1),
  'handbrake':((-.195,-.201,.89),(-.051,0,.518),25,1),
  'rearQuarter':((3.161,3.151,1.289),(1.359,.666,.682),71,1),
  'lower':((-2.407,-1.420,.744),(-2.01,-.73,.516),60,1),
  'lowerSide':((-1.914,-1.47,.592),(-1.926,-.80,.535),52,1),
  'cornerTop':((-2.106,-.573,1.119),(-1.869,-.674,.726),40,1),
  'cornerL':((-2.419,-1.295,1.054),(-1.934,-.694,.733),69,1),
  'cornerR':((-2.294,1.289,.953),(-1.939,.713,.733),62,1),
  'cornerOpen':((-2.259,-1.20,1.145),(-1.931,-.687,.714),56,33),
  'nose':((-3.174,-.91,1.06),(-1.944,-.58,.65),58,1),
  'wingPlan':((-2.004,-.697,1.23),(-1.889,-.677,.76),50,1),
  'hero':((-6.71,-6.344,2.964),(-.191,0,.674),71,1),
  'console':((-.204,-.045,.679),(-.410,.002,.646),19.6,1),
  'door':((-.01,-1.035,1.112),(-.477,-.19,.768),35.5,33),
  'cage':((.183,-1.893,.968),(-.320,-.565,.612),38,33),
  'cageR':((.183,1.893,.968),(-.320,.565,.612),38,33),
  'cageFoot':((-.219,-1.071,.663),(-.627,-.62,.414),49,33),
  'rearCage':((1.466,.068,.982),(.466,0,.828),19,33),
  'side':((-.125,-.682,1.044),(-.440,-.225,.821),26,1),
  'panel':((.018,-.327,1.071),(-.453,-.232,.778),24,1),
  'angle':((-.129,-.663,1.082),(-.483,-.276,.817),30,1),
  'close':((-.135,-.455,.982),(-.446,-.235,.814),25,1),
  'crew':((.097,-.038,.995),(-.515,-.053,.66),14.9,1),
}
base_exposure=scene.view_settings.exposure
for k in sys.argv[1:]:
    if k not in views:continue
    scene.cycles.samples=20 if large and k in ('hero','bumper','rearQuarter','handbrake','cage','cageR','cageFoot') else (10 if large else 4)
    if large:
        scene.render.resolution_x=1920 if k=='hero' else 1440
        scene.render.resolution_y=1200 if k=='hero' else 900
    scene.view_settings.exposure=base_exposure+(.68 if k=='console' else .18 if k=='handbrake' else .45 if k in ('mirrorProfile','driver','cage','cageR','cageFoot','rearCage') else 0)
    a,b,f,fr=views[k]
    scene.frame_set(fr)
    cam.location=a
    cam.rotation_euler=(Vector(b)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=f
    name=k+'.png'
    scene.render.filepath=str(reports/name)
    # A small studio softbox lights only this inspection render. It is
    # never saved to the car or exported to the browser.
    if k=='handbrake':
        fill=bpy.data.lights.new('Tunnel fill','AREA')
        fill.energy=4.2
        fill.shape='RECTANGLE'
        fill.size=.34
        fill.size_y=.105
        lamp=bpy.data.objects.new('Tunnel fill',fill)
        scene.collection.objects.link(lamp)
        lamp.location=(-.192,.042,1.022)
        lamp.rotation_euler=(Vector((.008,0,.47))-lamp.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.render.render(write_still=True)
    if k=='handbrake':
        bpy.data.objects.remove(lamp,do_unlink=True)
        bpy.data.lights.remove(fill)
print('Preview ready')
