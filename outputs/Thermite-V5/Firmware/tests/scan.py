"""Verify the synthetic PPM frames from the LCD test. Requires NumPy, OpenCV and zxing-cpp."""
from pathlib import Path
import sys
import cv2, zxingcpp
import numpy as np
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path.cwd()
counts=[0,0,0,0]; wrong=0
def decode(im):
 result=zxingcpp.read_barcode(im,formats=zxingcpp.BarcodeFormat.QRCode)
 return result.text if result else ''
captures=(base/'qrtest.txt').read_text().splitlines()
for line in captures:
 name,text=line.split()
 im=cv2.imread(str(base/name))
 assert im.shape==(240,135,3)
 # A digital resampling exercise only. No actual camera is simulated.
 points=np.float32([[0,0],[134,0],[134,239],[0,239]])
 dest=np.float32([[64,51],[332,19],[353,501],[42,476]])
 warp=cv2.warpPerspective(im,cv2.getPerspectiveTransform(points,dest),(390,550),borderValue=(52,52,52))
 blurred=cv2.GaussianBlur(warp,(5,5),1.0)
 values=[cv2.QRCodeDetector().detectAndDecode(im)[0],decode(im),decode(cv2.rotate(im,cv2.ROTATE_90_CLOCKWISE)),decode(blurred)]
 for i,actual in enumerate(values):
  counts[i]+=int(actual==text)
  wrong+=int(bool(actual) and actual!=text)
for caption,qty in zip(['OpenCV, native','ZXing, native','ZXing, 90 degree rotation','ZXing, oblique resampling with blur'],counts):
 print(f'{caption:<41s} {qty:d}/{len(captures):d}')
print(f'Incorrect decodes   {wrong:d}')
print('Digital rasters only. These checks do not verify camera acquisition, Wi-Fi association or radio performance.')
assert not wrong and counts[0]==counts[1]==len(captures) and len(captures)>0
