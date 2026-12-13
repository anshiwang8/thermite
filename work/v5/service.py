from checkfit import *
from itertools import product
import math
d=Path('outputs/Thermite-V5')
body=items['body'];lcd=items['cpu'];face=items['face'];rad=items['trayR']
def group(tag):
 return [p.stem for p in sorted((w/'mesh').glob(tag+'-*.stl')) if len(p.stem.split('-')[-1])==6]
def addparts(tag,offset):
 return {n:load(n).translate(offset) for n in group(tag)}
device=addparts('Compute',(91,50,7.8));w1=addparts('GroveB',(0,0,0));w2=addparts('PigtailB',(0,0,0))
def clear(asms):
 probs=[]
 for (i,x),(j,y) in product(*[list(q.items()) for q in asms]):
  a=x.bounding_box();b=y.bounding_box()
  if any(a[k]>=b[k+3]-1e-5 or b[k]>=a[k+3]-1e-5 for k in range(3)):continue
  ov=x^y
  if ov.volume()>.0001:probs.append((i,j,round(ov.volume(),5)))
 return probs
events=[];errors=[]
def test(label,probs):
 events.append(('FAIL' if probs else 'PASS')+'   '+label)
 if probs:print(label,probs[:4]);errors.extend(probs)
def shaft(x,y,z,r):
 return mf.Manifold.cylinder(45-z,r,quality=64).translate((x,y,z))
def lift(s,delta):
 return s.translate((0,0,delta))
def occupied(what,at,env,where):
 r=[]
 for z in at:
  x={k:lift(s,z) for k,s in what.items()}
  p=clear([x,env])
  if p: r.append((round(float(z),2),p))
 test(where,r)
if __name__=='__main__':
 shell={'body':body,'bezel':face,'tray':lcd,'radar':rad,'keeper':items['keeper']}
 hub={'hub':box((42,27,5.36),(68,73,8.595))}
 sensor={'board':box((16.5,30,7.4),(31.5,74,8.6)), 'front':box((17.7,33,6.55),(30.3,70,7.4)), 'rear':box((18.3,31,8.6),(29.7,72,11.9))}
 # Socket access volumes exclude the internal mating sections of the two flexible plugs.
 test('Controller body in the installed sled',clear([device,shell|hub|w1|w2]))
 test('Both installed harnesses against the printed parts',clear([w1|w2,shell]))
 grv={'HY plug':box((85,13.2,11.02),(97,26,15.97)), 'HY lift':box((85,13.2,11.02),(97,20,45))}
 test('Controller plug withdrawal by 6 mm and exit through the front',clear([grv,shell|device|hub]))
 sens={'sensor plug':box((18.90,17.8,8.85),(29.1,30,12.4)), 'plug lift':box((18.9,17.8,8.85),(29.1,23,45))}
 test('Sensor plug withdrawal by 7 mm and exit with bezel removed',clear([sens,{k:x for k,x in shell.items() if k!='bezel'}|sensor|hub]))
 test('USB-C overmould 16 x 8 mm on a straight approach, HY lead removed',clear([{'USB':box((83,-36,14.575),(99,26,22.575))},shell|device|w2|hub|sensor]))
 test('8 mm access probes to both side edges, 14.2 mm from back datum',clear([{'left':shaft(75,58.4,14.2,4),'right':shaft(107,35.8,14.2,4)},shell|device|w1|hub]))
 test('5.5 mm driver to controller sled with faceplate on',clear([{str(i):shaft(x,y,9.3,2.75) for i,(x,y) in enumerate(product([73.5,108.5],[26,74]))},shell|device|w1|w2|hub]))
 test('5.5 mm driver to all four radar mounts with faceplate off',clear([{str(i):shaft(x,y,12.9,2.75) for i,(x,y) in enumerate(product([11,37],[37,67]))},{k:x for k,x in shell.items() if k!='bezel'}|sensor|w1|w2|hub]))
 test('5.5 mm driver to the carrier with faceplate off',clear([{str(i):shaft(x,y,8.41,2.75) for i,(x,y) in enumerate(product([45.5,64.5],[31,69]))},{k:x for k,x in shell.items() if k!='bezel'}|device|w1|w2|sensor]))
 zz=np.arange(0,26.01,.25)
 occupied({'sled':lcd, 'controller':box((79,26,7.8),(103,74,21.30)), 'L screw':shaft(83,35.4,3.4,1.9),'R screw':shaft(99,35.4,3.4,1.9)},zz,{'case':body,'bezel':face,'trayR':rad}|w2|sensor|hub,'Controller + sled out through installed bezel, 105 heights')
 occupied({'carrier':rad,'keeper':items['keeper']}|sensor,zz,{'body':body,'cpu':lcd}|device|w1|hub,'Radar stack vertical clearance, bezel off and controller stays, 105 heights')
 # A full carrier body proxy at screw pilot centers is conservative above the posts only.
 occupied({'carrier':box((42,27,5.4),(68,73,8.595))},zz,{'body':body,'cpu':lcd,'tray':rad}|sensor|device,'Interface lift between the two mounted modules, 105 heights')
 print('\n'.join(events))
 note=['Insertion and service / V5, nominal millimetres','Printed geometry comes from the Inventor STL exports. Electronics and plugs use reference solids and clearance gauges.','Moving groups have their own retention screws removed and cable unplugged and moved aside.','Longitudinal plug and USB sweeps are continuous box gauges. Vertical lifts sample 0 through 26 mm in 0.25 mm steps.','The lead may flex while disconnecting. Force, hand comfort, manufacturing tolerances and flex life require a physical test.','']
 (d/'Checks'/'Service.txt').write_text('\n'.join(note+events)+'\n')
 if errors:raise SystemExit(1)
