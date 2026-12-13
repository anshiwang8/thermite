#pragma once
#include "controls.h"
#include <lgfx/utility/lgfx_qrcode.h>

namespace thermite {
constexpr uint16_t BG=0x08e5, MINT=0x76b7, INK=0xf79e, SUB=0x9638, WARM=0xfe87, DIM=0x11c8;
inline const char* screenStatus(Link k) {
  switch(k) {
    case Link::Data: return "Live";
    case Link::Stale: return "No update";
    case Link::Framing: return "Bad frame";
    case Link::Range: return "Check data";
    case Link::Serial: return "UART error";
    case Link::Config: return "Changing";
    case Link::Restart: return "Resuming";
    default: return "Waiting";
  }
}
// Fixed v4-Q (33 x 33 at three LCD pixels per module). Leave at least
// four modules of white on every side. Decode the packed grid explicitly:
// the library C module query can return a bit mask across a C++ bool ABI.
inline bool wifiText(char (&value)[64],const char* ssid,const char* key) {
  int n=snprintf(value,sizeof(value),"WIFI:T:WPA;S:%s;P:%s;;",ssid,key);
  return n>0 && n<=46;
}
template<class Canvas>
bool wifiCode(Canvas& device,const char* ssid,const char* key) {
  char value[64];
  uint8_t grid[144]{};
  QRCode code{};
  if (!wifiText(value,ssid,key) || lgfx_qrcode_getBufferSize(4)>sizeof(grid) ||
      lgfx_qrcode_initText(&code,grid,4,2,value)!=0 || code.size!=33) return false;
  device.fillRect(1,18,133,17,0xffff);
  device.fillRect(1,134,133,17,0xffff);
  device.fillRect(1,35,17,99,0xffff);
  device.fillRect(117,35,17,99,0xffff);
  for(int y=0;y<33;++y) for(int x=0;x<33;++x) {
    const int i=y*33+x;
    const bool dark=(grid[i>>3] & (0x80u>>(i&7)))!=0;
    device.fillRect(18+x*3,35+y*3,3,3,dark?0x0000:0xffff);
  }
  return true;
}
template <class Canvas>
struct Display {
  Canvas& screen;
  void line(int y,const char* t,uint16_t c=INK,int size=1,int x=6) {
    screen.setTextColor(c);
    screen.setTextSize(size);
    screen.setCursor(x,y);
    screen.print(t);
  }
  void draw(const Snapshot& s,Ms now,int mv,const Controls& controls,bool radioReady,const char* ssid,const char* password) {
    char b[90];
    const Page page=controls.page;
    if(page==Page::Dark) return;
    screen.fillScreen(BG);
    screen.setTextWrap(false);
    if(page==Page::Join && radioReady) {
      line(5,"JOIN DEVICE WI-FI",MINT);
      if(!wifiCode(screen,ssid,password)) line(72,"Enter key below",WARM);
      line(157,ssid,INK);
      line(171,password,WARM);
      line(188,"Then open",SUB);
      line(201,"http://192.168.4.1",MINT);
      line(222,"A   Hide network",SUB);
    } else {
      line(8,"THERMITE / 05",MINT);
      if(mv>0 && mv<10000) {
        snprintf(b,sizeof(b),"%.2fV",mv/1000.0);
        line(8,b,INK,1,99);
      }
      screen.fillRect(6,23,123,1,DIM);
      Link status=s.state(now);
      if(page==Page::Join) {
        line(38,"Wi-Fi off",WARM,2);
        line(79,"Local radar remains");
        line(92,"available on B.");
        line(118,"Restart to retry.",SUB);
        line(221,"B   Local display",MINT);
      } else if(page==Page::Choose) {
        line(37,"RADAR MODE",SUB);
        line(60,controls.choice==Mode::Multi?"Multi":"Single",WARM,2);
        line(95,"Changes the module");
        line(108,"setting. Check B");
        line(121,"for confirmation.");
        line(148,"B   Switch choice",SUB);
        line(166,"A   Apply",MINT,2);
        line(196,"Hold B to cancel",SUB);
        line(211,"Closes in 10 s",SUB);
      } else {
        bool valid=status==Link::Data;
        line(34,screenStatus(status),valid?MINT:WARM,2);
        if(page==Page::Stats) {
          snprintf(b,sizeof(b),"Frames   %lu",(unsigned long)s.seq);line(63,b);
          snprintf(b,sizeof(b),"Framing  %lu",(unsigned long)s.bad);line(78,b);
          snprintf(b,sizeof(b),"Range    %lu",(unsigned long)s.rejected);line(93,b);
          snprintf(b,sizeof(b),"UART     %lu",(unsigned long)s.errors);line(108,b);
          snprintf(b,sizeof(b),"Last     %s",label(s.mode));line(132,b,MINT);
          snprintf(b,sizeof(b),"Command  %s",label(s.result));line(147,b,s.result==Command::Applied?MINT:WARM);
          if(valid) {
            snprintf(b,sizeof(b),"Age      %lu ms",(unsigned long)s.age(now));line(163,b);
          } else line(163,"No fresh report",WARM);
          line(196,"B   Positions",SUB);
        } else {
          if(valid) {
            snprintf(b,sizeof(b),"%u SLOTS   %lu ms",unsigned(s.count),(unsigned long)s.age(now));
            line(60,b,SUB);
            if(s.count) {
              line(80,"ID     X m     Y m",SUB);
              for(uint8_t i=0;i<s.count;++i) {
                const Point& p=s.p[i];
                snprintf(b,sizeof(b),"%u %+4.1f %3.1f",unsigned(p.slot),p.x*.001,p.y*.001);
                line(95+23*i,b,INK,2);
              }
            } else {
              line(87,"Zero slots reported");
              line(107,"Occupancy unknown",WARM);
            }
            line(170,"Raw sensor axes",SUB);
          } else {
            line(78,"Positions hidden");
            if(status==Link::Config || status==Link::Restart) line(95,"Waiting for radar",SUB);
            else if(status==Link::Range) {line(95,"Outside display",SUB);line(108,"limits or bad data",SUB);}
            else {line(95,"Check sensor power",SUB);line(108,"and UART wiring",SUB);}
            line(135,"Occupancy unknown",WARM);
          }
          line(196,"B   Diagnostics",SUB);
        }
        line(209,"A   Wi-Fi",radioReady?MINT:WARM);
        if (valid) line(222,"Hold B   Set mode",SUB);
      }
    }
  }
};
} // namespace thermite
