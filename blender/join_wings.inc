# The wings curve from the nose into the side panels. Keep one vertex per
# boundary station and independent loop UVs for the livery on either side.
def weld_front():
    body=bpy.data.objects['Bodywork • Graphics / bonnet']
    panels=[body,bpy.data.objects['Nose and grille • Graphics / bonnet']]
    panels.extend(o for o in sc.objects if o.name.startswith('Evoluzione • flared side panels'))
    assert len(panels)==4
    for part in panels:
        part.data.uv_layers.active.name='UVMap'
    with bpy.context.temp_override(active_object=body,object=body,selected_editable_objects=panels,selected_objects=panels):
        bpy.ops.object.join()
    body.name='Bodywork • continuous front wings'
    bm=bmesh.new()
    bm.from_mesh(body.data)
    seam=[]
    for v in bm.verts:
        x,y,z=v.co
        if abs(x+1.9)<1e-6 and abs(y)>.59 and z>.50999:
            seam.append(v)
        elif -1.900001<=x<=-.83499 and abs(y)>.70 and abs(z-shoulder(x))<2e-6:
            seam.append(v)
    initial=len(bm.verts)
    bmesh.ops.remove_doubles(bm,verts=seam,dist=.000002)
    print('Welded wing vertices',initial-len(bm.verts))
    assert initial-len(bm.verts)>60
    bm.normal_update()
    bm.to_mesh(body.data)
    bm.free()
    body.data.update()
weld_front()
# Adjust the painted panels only after welding, preserving their common seam.
for ob in bpy.data.collections[body].objects:
    if ob.type=='MESH' and ob.name.startswith(('Bodywork • continuous front wings',
            'Bodywork • Weatherstripping','Bodywork • Bianco','Fender return','Bonnet seal')):
        fit_front_panel(ob)
