#pragma once
#include <stdint.h>
#include <string.h>

// Ai-Thinker Rd-03D_V2 Quick Start Guide, section 3.6.
struct PointReport {
  int16_t x, y, speed;
  uint16_t resolution;
  uint8_t slot;
};
struct Snapshot {
  uint32_t time;
  uint8_t count;
  PointReport target[3];
};
class Decoder {
  uint8_t buf[30]{};
  int used=0;
  static uint16_t word(const uint8_t *b) { return uint16_t(b[0]) | (uint16_t(b[1])<<8); }
  static int16_t signedValue(const uint8_t *b) {
    uint16_t n=word(b);
    return (n&0x8000) ? int16_t(n&0x7fff) : -int16_t(n);
  }
public:
  bool push(uint8_t b, Snapshot& frame) {
    const uint8_t header[]={0xaa,0xff,0x03,0};
    buf[used++]=b;
    while(used && memcmp(buf,header,used<4 ? used : 4)!=0) {
      --used;
      memmove(buf,buf+1,used);
    }
    if(used<30) return false;
    if(buf[28]!=0x55 || buf[29]!=0xcc) {
      memmove(buf,buf+1,29);
      used=29;
      return false;
    }
    used=0;
    frame={};
    for(uint8_t s=0;s<3;++s) {
      const uint8_t *p=&buf[4+s*8];
      if(!(word(p)|word(p+2)|word(p+4)|word(p+6))) continue;
      frame.target[frame.count++]={signedValue(p),signedValue(p+2),signedValue(p+4),word(p+6),uint8_t(s+1)};
    }
    return true;
  }
};
