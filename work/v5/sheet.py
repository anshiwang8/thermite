import sys
from pathlib import Path
from PIL import Image,ImageDraw
w=Path('work/v5')
def make(l,cw,ch,n=2):
 a=Image.new('RGB',(cw*n,ch*((len(l)+n-1)//n)),'#f5f7f5')
 for i,name in enumerate(l):
  im=Image.open(w/(name+'.png')).convert('RGBA');im.thumbnail((cw-4,ch-4))
  a.paste(im,(cw*(i%n)+(cw-im.width)//2,ch*(i//n)+(ch-im.height)//2),im)
 a.save(w/'sheet.png')
make(sys.argv[1:],500,380)
