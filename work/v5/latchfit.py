from checkfit import *
d=Path('outputs/Thermite-V5')
plate=items['dock'];housing=items['body']
def flex(xyz,amount):
 x,y,z=xyz
 if not (33.9<=y<=58.1 and z>=1.3 and (x<2 or x>116)):return xyz
 r=(z-1.3)/16.3
 shape=.5*r*r*(3-r) if r<1 else (1+1.5*(r-1))
 return (x+(-1 if x<3 else 1)*amount*shape,y,z)
def delta(z):return min(1,(z-17.6)/3)
# Measure actual chord to the crest, then test the clearance in both release directions.
gauges=[0,1.25,1.5,1.75]
sweep=[]
for travel in gauges:
 bent=plate.warp(lambda p:flex(p,travel))
 assert bent.status()==mf.Error.NoError
 for x in ((0.,) if travel<=1.25 else (-.24,0.,.24)):
  tests=[]
  for i in range(49):
   z=i*.5
   # Below the tip, rails are symmetric and the housing moves straight up.
   a=housing.translate((x,0,z))
   volume=max(0,(a^bent).volume())
   tests.append(volume)
  hits=sum(v>1e-4 for v in tests)
  print('Travel',travel,x,'hits',hits,'peak mm3',round(max(tests),3))
  sweep.append((travel,x,hits,max(tests)))
assert sweep[0][2]>0
assert all(x[2]==0 for x in sweep if x[0]>=1.5)
r=['Latch motion study | V5','', 'Geometry only. Each side tab is displaced outwards at its lower hook using a cantilever-shaped', 'displacement field. This does not model printed material, layer adhesion, force or fatigue.', 'Housing removal was sampled at 49 positions from seated to +24 mm, with the tabs held open.', 'The straight-pull locked case is the positive control. Pin and wall retention are outside this test.', '', 'Tab travel mm     X offset mm     Overlap samples     Peak volume mm3']
r += [f'{t:8.2f}          {x:8.2f}              {n:2d}               {v:8.3f}' for t,x,n,v in sweep]
r+=['','PASS  Both tabs opened by 1.50 mm clear the sampled travel at +/-0.24 mm lateral offset.','Test by hand on the separate snap coupons before printing a complete chassis.']
(d/'Checks'/'Latch-motion.txt').write_text('\n'.join(r))

