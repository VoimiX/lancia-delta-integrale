# The rear quarters terminate at the bumper joint. Wrap the white bumper
# to the rear wheel openings and keep its flat face under the Michelin marks.
def rear_bumper():
    # Height, rear face, half width at the corner and relief at the arch.
    stations=[
        (.184,1.817,.762,-.024),(.185,1.829,.772,-.015),
        (.189,1.837,.780,-.009),(.197,1.841,.787,-.006),
        (.223,1.844,.794,-.004),(.259,1.847,.803,-.003),
        (.300,1.851,.811,-.002),(.304,1.852,.812,-.002),
        (.307,1.854,.814,-.001),(.309,1.860,.819,.001),
        (.312,1.863,.823,.003),(.316,1.864,.825,.004),
        (.326,1.864,.826,.004),(.346,1.864,.827,.004),
        (.383,1.864,.827,.004),(.422,1.864,.827,.004),
        (.442,1.864,.827,.004),(.455,1.863,.826,.004),
        (.464,1.860,.823,.003),(.469,1.855,.818,.001),
        (.473,1.848,.812,-.002),(.475,1.840,.804,-.006),
        (.476,1.828,.792,-.012)]
    vs=[]
    faces=[]
    for i,(z,tail,w,d) in enumerate(stations):
        reach=rear_arch_limit(z)
        width=sy(reach,z)+d
        radius=.063
        nose=reach+.0038
        side=[(nose,.717),(nose,width-.012),(nose,width-.006),
              (nose+.0006,width-.003),(nose+.002,width-.001),
              (nose+.004,width-.0002),(nose+.007,width)]
        for t in seq(0,1,16)[1:-1]:
            side.append((mix(nose+.007,tail-radius,t),mix(width,w,t*t*(3-2*t))))
        for a in seq(0,pi/2,24):
            side.append((tail-radius+radius*sin(a),w-radius+radius*cos(a)))
        for y in (.70,.59,.46,.31,.16):
            side.append((tail,y))
        section=side+[(x,-y) for x,y in reversed(side)]
        n=len(section)
        vs.extend((x,y,z) for x,y in section)
        if i:
            for j in range(n):
                a=(i-1)*n+j
                b=(i-1)*n+(j+1)%n
                faces.append((a,b,b+n,a+n))
    faces.extend([tuple(range(n)),tuple(range(len(vs)-n,len(vs)))])
    panel=mesh('Rear bumper • wraparound cover',vs,faces,white,smooth=True,closed=True)
    for face in panel.data.polygons:
        if len(face.vertices)>4:face.use_smooth=False
    for s in sides:
        # A recessed dark joint runs along the foot of the quarter panel.
        def joint(u,t):
            z=mix(.468,.482,t)
            x=mix(rear_arch_limit(z),1.769,u)
            return (x,s*(sy(x,.482)-mix(.006,.00015,t)),z)
        grid('Rear bumper • side joint',seq(0,1,52),[0,.62,.86,1],joint,trim,s*ey)
rear_bumper()
