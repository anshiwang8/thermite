// Native test of the exact byte-stream parser used by the optional firmware.
#include "radar.h"
#include <assert.h>
#include <stdio.h>
static unsigned seed = 4391;
static unsigned nextRand(){seed = 1664525u*seed + 1013904223u; return seed;}
static void put(uint8_t *b,int x) {
  unsigned value = x < 0 ? -x : 0x8000u + x;
  b[0] = value & 255; b[1] = value >> 8;
}
static int randomValue(int n){return int(nextRand() % (2*n+1))-n;}
int main(){
  Decoder decoder;
  Snapshot out{};
  for(int i=0; i<50000; ++i){
    uint8_t b[30]={0xaa,0xff,3,0};
    b[28]=0x55; b[29]=0xcc;
    int targets = (nextRand()>>8)&3;
    int xs[3],ys[3],vs[3];
    for(int j=0;j<targets;++j){
      xs[j]=randomValue(7000); ys[j]=randomValue(8000); vs[j]=randomValue(1250);
      put(b+4+j*8,xs[j]); put(b+6+j*8,ys[j]); put(b+8+j*8,vs[j]);
      b[10+j*8]=0x4a; b[11+j*8]=1;
    }
    // Noise without a complete valid header, and a malformed frame before each recovery.
    for(unsigned j=nextRand()%30;j>0;j--) assert(!decoder.push(nextRand()%128,out));
    uint8_t corrupt[30]={0xaa,0xff,3,0};
    corrupt[28]=0x55;
    for(int j=0;j<30;j++) assert(!decoder.push(corrupt[j],out));
    for(int j=0;j<30;j++) assert(decoder.push(b[j],out)==(j==29));
    assert(out.count==targets);
    for(int j=0;j<targets;j++){
      auto p=out.target[j];
      assert(p.x==xs[j] && p.y==ys[j] && p.speed==vs[j] && p.slot==j+1 && p.resolution==330);
    }
  }
  puts("PASS  50000 good and 50000 broken-trailer frames interspersed with noise, seed 4391.");
  puts("UART payload corruption cannot generally be detected. The wire protocol has no checksum.");
}
