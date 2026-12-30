cams['cabin']=camera('08  •  Cockpit',(.097,-.038,.995),(-.515,-.053,.66),14.9)
cams['pedals']=camera('09  •  Pedals',(-.215,-.414,.535),(-.625,-.349,.440),27)
cams['gearbox']=camera('10  •  Gearbox',(-.482,-1.099,1.119),(-1.244,-.342,.515),42)
if 'corner' in sys.argv:cams['corner']=camera('Corner study',(-2.436,-.438,.750),(-2.055,-.391,.715),75)
exec(source(src,'def soft(','soft(\'Key\''))
soft('Dash fill',(.06,-.2,1.172),(-.48,0,.7),.55,.21,4.7,(1,.952,.888))
soft('Footwell bounce',(-.324,-.319,.577),(-.681,-.35,.405),.17,.102,.76,(.86,.921,1))
cams['tail']=camera('11  •  Rear lamps',(3.92,.395,.855),(1.802,0,.643),43)


cams['panel']=camera('12  •  Monte Carlo instruments',(.018,-.327,1.071),(-.453,-.232,.778),24)
cams['door']=camera('13  •  Driver side with door open',(-.01,-1.035,1.112),(-.477,-.19,.768),35.5)
