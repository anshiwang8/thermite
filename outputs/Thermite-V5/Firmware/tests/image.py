"""Offline check of the supplied merged ESP32 image. Python 3.9+. No device access."""
import hashlib
from pathlib import Path
import struct, sys
if not __debug__: raise RuntimeError("Enable assertions for verification")
fw=Path(__file__).resolve().parent.parent
image=fw/'Thermite-V5-K016-P2.bin'
data=image.read_bytes()
def u32(n):return struct.unpack_from('<I',data,n)[0]
def validate(at,label):
 assert data[at]==0xe9 and 0<data[at+1]<=16 and data[at+23]==1
 assert data[at+12:at+14]==b'\0\0'  # ESP32
 pos=at+24
 chk=0xef
 for _ in range(data[at+1]):
  length=u32(pos+4);pos+=8
  assert 0<=length<=len(data)-pos
  for b in data[pos:pos+length]:chk^=b
  pos+=length
 pos=(pos//16+1)*16-1
 assert data[pos]==chk and hashlib.sha256(data[at:pos+1]).digest()==data[pos+1:pos+33]
 print(f'PASS  {label} at 0x{at:X}. {data[at+1]} segments. Checksum 0x{chk:02X} and SHA-256 valid.')
 return pos+33
assert validate(0x1000,'Bootloader')<=0x8000
end=validate(0x10000,'Application')
assert end==len(data)
parts={};i=0x8000
while data[i:i+2]==b'\xaaP':
 magic,typ,sub,base,length,name,flags=struct.unpack_from('<HBBII16sI',data,i)
 parts[name.split(b'\0')[0].decode()]=(base,length)
 assert base+length<=0x400000
 i+=32
assert data[i:i+2]==b'\xeb\xeb' and hashlib.md5(data[0x8000:i]).digest()==data[i+16:i+32]
assert parts['otadata']==(0xe000,8192) and parts['app0']==(0x10000,0x140000)
assert end<=sum(parts['app0'])
ranges=sorted(parts.values())
assert all(a[0]+a[1]<=b[0] for a,b in zip(ranges,ranges[1:]))
print(f'PASS  Partition table digest and bounds. Application uses {len(data)-65536} of {parts["app0"][1]} bytes.')
body=(fw/'src'/'phone.h').read_text(encoding='utf-8-sig').split('R"THERMITE(')[1].split(')THERMITE"')[0].encode('utf-8')
assert data.count(body)==1 and b'SIMULATED DATA' not in data
print('PASS  Tested phone page is present byte for byte. No offline demo data selector in the image.')
if len(sys.argv)==2:
 folder=fw/'.pio/build/thermite'
 for start,binary in [(0x1000,folder/'bootloader.bin'),(0x8000,folder/'partitions.bin'),(0xe000,Path(sys.argv[1])),(0x10000,folder/'firmware.bin')]:
  side=binary.read_bytes()
  assert data[start:start+len(side)]==side
 print('PASS  All four sections match the compiler outputs and the framework boot_app0 image.')
print('SHA-256',hashlib.sha256(data).hexdigest())
print('Image verification only. No controller was programmed.')
