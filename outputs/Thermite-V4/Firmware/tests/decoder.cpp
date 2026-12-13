#include "radar.h"
#include <assert.h>
#include <stdio.h>
static int feed(Decoder& d,Snapshot& p,const uint8_t *f,int count=30){
  int n=0; for(int i=0;i<count;i++)n+=d.push(f[i],p);
  return n;
}
int main(){
  uint8_t f[30]={0xaa,0xff,3,0,0x0e,3,0xb1,0x86,0x10,0,0x4a,1};
  f[28]=0x55; f[29]=0xcc;
  Decoder decoder; Snapshot p;
  assert(feed(decoder,p,f)==1);
  assert(p.count==1 && p.target[0].x==-782 && p.target[0].y==1713 && p.target[0].speed==-16 && p.target[0].resolution==330);
  puts("PASS  Ai-Thinker section 3.6 example (-782, 1713) mm, -16 cm/s, 330 mm.");
  memcpy(f+12,f+4,8);memcpy(f+20,f+4,8);f[13]|=128;
  assert(feed(decoder,p,f) && p.count==3 && p.target[1].x==782 && p.target[2].slot==3);
  memset(f+4,0,16); assert(feed(decoder,p,f) && p.count==1 && p.target[0].slot==3);
  memset(f+20,0,8); assert(feed(decoder,p,f) && !p.count);
  puts("PASS  Three slots, positive X, missing slots and empty frame.");
  for(int n=1;n<30;n++){
    Decoder d;
    assert(!feed(d,p,f,n));assert(feed(d,p,f)==1);
  }
  f[29]=0;
  assert(!feed(decoder,p,f));
  f[29]=0xcc;
  assert(feed(decoder,p,f)==1);
  uint8_t junk[]={0x31,0xaa,0xaa,0xff,3,0,0,0x55,0xcc};
  assert(!feed(decoder,p,junk,sizeof(junk)));
  assert(feed(decoder,p,f)==1);
  puts("PASS  All partial frame lengths, bad trailer and overlapping header recovery.");
}
