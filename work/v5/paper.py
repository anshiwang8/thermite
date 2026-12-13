from pathlib import Path
import pypdf,pymupdf
import numpy as np
d=Path('outputs/Thermite-V5')
f=d/'Print/Full-size-fit.pdf'
assert f.read_bytes()==Path('output/pdf/Thermite-V5-Fit.pdf').read_bytes()
sheet=pypdf.PdfReader(f)
assert len(sheet.pages)==1
txt=sheet.pages[0].extract_text()
assert all(x in txt for x in ['StickC-Plus2','Rd-03D_V2','100 mm','50 mm','9.4','16','10.2','12','100%','Seat all four rings'])
# Read vector coordinates back from the actual PDF in paper millimetres.
doc=pymupdf.open(f)
page=doc[0]
rects=page.get_drawings()
bounds=np.array([list(x['rect']) for x in rects])*25.4/72
assert np.allclose([page.rect.width,page.rect.height],[612,792])
log=['Full-size paper fit sheet / exported vector coordinates, mm','Letter page, 215.9 x 279.4, at 100%. Checked line centres with a 0.002 mm file tolerance.','']
def rect(name,x,y,w,h):
 target=np.array([x,y,x+w,y+h])
 delta=abs(bounds-target[None,:]).max(axis=1).min()
 assert delta<.002,(name,delta)
 log.append(f'PASS  {name:<31s} {w:6.2f} x {h:6.2f}')
rect('Horizontal ruler',101,17.5,100,0)
rect('Vertical ruler',17,80,0,50)
rect('Dock',21.5,55.5,126,98)
rect('Chassis',25.5,58.5,118,92)
rect('Tray',32.5,73,34,52.5)
rect('Sled',95.5,73,42,56.5)
rect('Radar',42,76.5,15,44)
rect('Carrier',67.5,77.5,26,46)
rect('Controller',104.5,76.5,24,48)
rect('Radar plug',44.4,120.5,10.2,5.2)
rect('Controller plug',110.5,124.5,12,6.8)
rect('Rear view controller',93.5,175.2,24,48)
for x,y in [(71,81.5),(71,119.5),(90,81.5),(90,119.5),(108.5,115.1),(124.5,115.1),(97.5,213.8),(113.5,213.8)]:
 rect('Hole at (%g, %g)'%(x,y),x-1.3,y-1.3,2.6,2.6)
for block in page.get_text('blocks'):
 x0,y0,x1,y1=block[:4]
 assert min(x0,y0,612-x1,792-y1)>22
log+=['','PASS  The carrier pattern is 19 x 38. Controller inserts are 16 apart and 9.4 from the port edge.',
'The PDF dimensions do not verify a printer. Check both scales on the printed copy before comparison.']
(d/'Checks/Paper.txt').write_text('\n'.join(log)+'\n')
print(*log[-2:],sep='\n')
