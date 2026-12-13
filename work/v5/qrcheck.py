from pathlib import Path
import cv2, numpy as np
w=Path('work/v5')
p=w/'build/screen'
d=Path('outputs/Thermite-V5/Checks')
frames=[cv2.imread(str(p/(k+'.ppm'))) for k in ['live','stats','mode','join']]
cv2.imwrite(str(w/'screen.png'),cv2.resize(np.hstack(frames),None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST))
errors=[]
print('OpenCV',cv2.__version__)
for line in (p/'qrtest.txt').read_text().splitlines():
 name,want=line.split()
 im=cv2.imread(str(p/name));decoded,pts,_=cv2.QRCodeDetector().detectAndDecode(im)
 if want!=decoded:errors.append((name,decoded))
print('Decoded on full LCD digital captures',40-len(errors),'of 40. Misses',errors[:5])
with (d/'Display.txt').open('a',encoding='utf-8') as f:
 f.write(f'OpenCV {cv2.__version__} read back {40-len(errors)}/40 Wi-Fi payloads from 135 x 240 synthetic LCD captures.\n')
 f.write('These are in-memory raster tests using the pinned M5GFX QR encoder and bitmap font. Display hardware, cameras, Wi-Fi association and RF were not tested.\n')

