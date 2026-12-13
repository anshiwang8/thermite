from pathlib import Path
import sys,io,base64,re
from PIL import Image
w=Path('work/v5')
raw=Path(sys.argv[1])
s=raw.read_text(encoding='utf8')
if '@@open@@' in s:(w/'build/inline-source.html').write_text(s,encoding='utf8')
else:s=(w/'build/inline-source.html').read_text(encoding='utf8')
for name in re.findall(r'@@(\w+)@@',s):
 im=Image.open(w/(name+'.png'))
 b=io.BytesIO()
 im.save(b,format='WEBP',quality=88)
 print(name,len(b.getbuffer()))
 s=s.replace('@@'+name+'@@','data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode())
assert '@@' not in s and len(s.encode())<1000000 and '\\n' not in s and '\\"' not in s
raw.write_text(s,encoding='utf8')
print('saved',len(s.encode()))
print(re.sub('data:image/webp;base64,[^"]*','webp',raw.read_text(encoding='utf8')).splitlines()[23])
