// Run simulated slot reports through the unmodified production V5 stream decoder.
#include "../../outputs/Thermite-V5/Firmware/src/radar.h"
#include <cstdio>
#include <cstdlib>
using namespace thermite;
void put(uint8_t* b,int v){
 unsigned n=std::abs(v) | (v>0 ? 0x8000 : 0);
 b[0]=n&255; b[1]=n>>8;
}
int main(){
 int fresh, t, n;
 Radar device;
 while(std::scanf("%d%d%d",&fresh,&t,&n)==3){
  if(!t) device=Radar{};
  if(fresh){
   uint8_t b[30]={0xaa,0xff,3,0};
   b[28]=0x55;b[29]=0xcc;
   for (int i=0;i<n;++i){
    int x,y,s; if(std::scanf("%d%d%d",&x,&y,&s)!=3)return 2;
    put(b+i*8+4,x);put(b+i*8+6,y);put(b+i*8+8,s);
    b[i*8+10]=74;b[i*8+11]=1; // 330 mm illustrative cell
   }
   for(uint8_t v:b) device.feed(v,t);
  }
  device.tick(t);
  char buf[1024];
  if(!serialize(device.snapshot(),t,0,buf,sizeof buf)) return 3;
  puts(buf);
 }
}
