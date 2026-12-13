// Uses the same bundled M5GFX QR encoder and font bytes as the board build.
// Compile against src, M5GFX/src and the lgfx_qrcode.c object from M5GFX.
// In memory LCD test surface. This does not test an LCD panel or a phone camera.
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "display.h"
#define PROGMEM
#include "lgfx/Fonts/glcdfont.h"
using namespace thermite;
#ifdef NDEBUG
#error Test must run with assertions enabled
#endif
struct LCD {
  int x=0,y=0,size=1;
  unsigned color=0;
  bool join=false;

  uint16_t data[240][135]{};
  uint8_t taken[240][135]{};
  void reserve(int l,int t,int w,int h) {
    assert(l>=0 && l+w<=135 && t>=0 && t+h<=240);
    for(int dy=0;dy<h;dy++)for(int dx=0;dx<w;dx++){
      assert(!taken[t+dy][l+dx]);
      taken[t+dy][l+dx]=1;
    }
  }
  void pixels(int l,int t,int w,int h,int c){
    for(int dy=0;dy<h;dy++)for(int dx=0;dx<w;dx++)data[t+dy][l+dx]=uint16_t(c);
  }
  void fillScreen(unsigned c){memset(taken,0,sizeof(taken));pixels(0,0,135,240,c);join=false;}
  void setTextWrap(bool) {}
  void setTextColor(unsigned c){color=c;}
  void setTextSize(int v){size=v;}
  void setCursor(int left,int top){x=left;y=top;}
  void fillRect(int l,int t,int w,int h,unsigned c){if(l==1 && t==18 && w==133 && h==17)join=true;reserve(l,t,w,h);pixels(l,t,w,h,c);}
  void print(const char* str){
    if(x+int(strlen(str))*6*size>135)fprintf(stderr,"Overflow %s\n",str);
    reserve(x,y,int(strlen(str))*6*size,8*size);
    for(int k=0;str[k];++k){
      for(int i=0;i<5;++i)for(int j=0;j<8;++j)
       if(font[(unsigned char)str[k]*5+i]&(1<<j))pixels(x+i*size,y+j*size,size,size,color);
      x+=6*size;
    }
  }
  void save(const char* name) {
    FILE* fp=fopen(name,"wb");
    assert(fp);fprintf(fp,"P6\n135 240\n255\n");
    for(auto& row:data)for(auto v:row){
      fputc((v>>11)*255/31,fp); fputc(((v>>5)&63)*255/63,fp);fputc((v&31)*255/31,fp);
    }
    fclose(fp);
  }
};
int main(int argc,char**argv) {
  LCD lcd;
  Display<LCD> ui{lcd};
  Snapshot s{};
  s.at=12;s.seen=true;s.link=Link::Data;s.mode=Mode::Multi;s.result=Command::Applied;
  s.count=3;s.p[0]={1,-782,1713,-16,330};s.p[1]={2,1780,3200,0,330};s.p[2]={3,-2140,4710,21,330};
  s.seq=1253;
  Controls c{};
  const char* network="Thermite-A123";
  const char* key="TEST23456789";
  const char* file[]={"live.ppm","join.ppm","stats.ppm","mode.ppm"};
  for(int i=0;i<4;++i) {
    c.show(Page(i),10);
    ui.draw(s,54,3890,c,true,network,key);
    if(argc==2 && !strcmp(argv[1],"--images")) lcd.save(file[i]);
    if(i==1){char text[64];assert(wifiText(text,network,key) && !strcmp(text,"WIFI:T:WPA;S:Thermite-A123;P:TEST23456789;;"));}
  }
  s.seq=s.errors=s.rejected=s.bad=UINT32_MAX;s.p[0]={3,-8000,0,32767,65535};
  unsigned n=0;
  for(unsigned page=0;page<4;++page)
   for(unsigned status=0;status<8;++status)
    for(unsigned command=0;command<6;++command)
     for(unsigned mode=0;mode<3;++mode)
      for(unsigned slots=0;slots<=3;++slots)
       for(unsigned radio=0;radio<2;++radio){
        c.show(Page(page),13);s.link=Link(status);s.count=slots;
        s.result=Command(command);s.mode=Mode(mode);
        ui.draw(s,1011,4090,c,radio,network,key);
        assert(lcd.join==(page==1 && radio));
        ++n;
       }
  printf("PASS  %u LCD combinations. Font0 cell bounds, overlap, QR privacy and Wi-Fi payload checked.\n",n);
  if(argc==2 && !strcmp(argv[1],"--images")) {
    c.show(Page::Join,12);
    uint32_t rnd=124196;
    char secret[13]={},ssid[20]={},filename[40]={};
    const char* symbols="ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
    FILE* log=fopen("qrtest.txt","w");assert(log);
    for(int k=0;k<40;++k) {
      for(int i=0;i<12;++i){
        rnd=rnd*1664525UL+1013904223UL;
        secret[i]=symbols[rnd>>27];
      }
      snprintf(ssid,sizeof(ssid),"Thermite-%04X",unsigned(rnd&65535));
      ui.draw(s,1011,3890,c,true,ssid,secret);
      snprintf(filename,sizeof(filename),"code%02d.ppm",k);
      lcd.save(filename);
      char text[64];assert(wifiText(text,ssid,secret));fprintf(log,"%s %s\n",filename,text);
    }
    fclose(log);
  }
}
