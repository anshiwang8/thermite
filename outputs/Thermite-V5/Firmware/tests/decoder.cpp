// Compile without NDEBUG. No host libraries beyond a C++11 runtime are needed.
#include "controls.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
#ifdef NDEBUG
#error Assertions must be enabled for this test.
#endif
using namespace thermite;
const uint8_t vendor[30]={0xaa,0xff,3,0,0x0e,3,0xb1,0x86,0x10,0,0x4a,1,
                         0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0x55,0xcc};
const uint8_t enter[]={0xfd,0xfc,0xfb,0xfa,4,0,0xff,0,1,0,4,3,2,1};
const uint8_t ok[]={0xfd,0xfc,0xfb,0xfa,8,0,0xff,1,0,0,1,0,0x40,0,4,3,2,1};
const uint8_t end[]={0xfd,0xfc,0xfb,0xfa,2,0,0xfe,0,4,3,2,1};
void feed(Radar& r,const uint8_t *a,size_t size,Ms ms){
  for(size_t i=0;i<size;i++) r.feed(a[i],ms);
}
void ack(Radar& r,uint8_t step,Ms ms,uint8_t err=0) {
  uint8_t a[]={0xfd,0xfc,0xfb,0xfa,4,0,step,1,err,0,4,3,2,1};
  feed(r,a,sizeof(a),ms);
}
void write16(uint8_t* a,int v) {
  int bits = v < 0 ? -v : v|0x8000;
  a[0]=uint8_t(bits);
  a[1]=uint8_t(bits>>8);
}
void slot(uint8_t *f,int i,int x,int y,int v) {
  uint8_t *a=f+4+8*i;
  write16(a,x);
  write16(a+2,y);
  write16(a+4,v);
  a[6]=0x4a;
  a[7]=1;
}
void dump(const Snapshot& s,Ms now,bool json) {
  char dst[512]={};
  size_t len=serialize(s,now,3890,dst,sizeof(dst));
  assert(len==strlen(dst) && len>100 && len<sizeof(dst));
  for(size_t limit=0;limit<=len;++limit) {
    unsigned char space[512];
    memset(space,0x5a,sizeof(space));
    assert(!serialize(s,now,3890,(char*)space,limit) && space[limit]==0x5a);
  }
  if (s.state(now)!=Link::Data) assert(strstr(dst,"\"targets\":[],\"cell\":[]"));
  if(json) puts(dst);
}
int main(int argc,char**argv) {
  if (argc==2 && (!strcmp(argv[1],"--stream") || !strcmp(argv[1],"--empty-stream"))) {
    // 10 seconds of 10 Hz input with two polls per sensor report.
    Radar stream;
    uint8_t v[30];memcpy(v,vendor,30);
    if(!strcmp(argv[1],"--empty-stream"))memset(v+4,0,24);
    else slot(v,0,-782,1713,0);
    for(int i=0;i<100;++i) {
      Ms ms=Ms(i)*100;
      feed(stream,v,30,ms);
      dump(stream.snapshot(),ms+2,true);dump(stream.snapshot(),ms+52,true);
    }
    return 0;
  }
  bool json=argc>1 && !strcmp(argv[1],"--json");
  Radar r;
  const Snapshot& s=r.snapshot();
  assert(s.state(0)==Link::Wait && s.age(0)==UINT32_MAX && !r.request(Mode::Multi,0));
  dump(s,0,json);
  feed(r,vendor,30,20);
  assert(s.seq==1 && s.count==1 && s.p[0].x==-782 && s.p[0].y==1713
      && s.p[0].speed==-16 && s.p[0].cell==330 && s.age(42)==22);
  dump(s,42,json);
  assert(s.state(1019)==Link::Data && s.state(1020)==Link::Stale);
  dump(s,1020,json);
  r.tick(1021);
  assert(!s.count && !s.p[0].slot && s.seq==1);
  if(!json)puts("PASS  Manufacturer example, no report at boot, 999/1000 ms boundary and stale data deletion.");
  uint8_t f[30];
  memcpy(f,vendor,30);
  slot(f,1,1780,3200,0);
  slot(f,2,-2140,4710,21);
  feed(r,f,30,1100);
  assert(s.count==3 && s.p[1].speed==0 && s.p[2].slot==3 && s.p[2].speed==21);
  dump(s,1120,json);
  memset(f+4,0,16);
  feed(r,f,30,1200);
  assert(s.count==1 && s.p[0].slot==3);
  memset(f+20,0,8);
  feed(r,f,30,1300);
  assert(s.count==0 && s.state(1310)==Link::Data);
  dump(s,1310,json);
  slot(f,0,0,8000,-32767);
  feed(r,f,30,1400);
  assert(s.count==1 && s.p[0].speed==-32767);
  slot(f,2,1,8000,32767);
  feed(r,f,30,1500);
  assert(!s.count && s.link==Link::Range && s.rejected==1);
  dump(s,1515,json);
  slot(f,2,0,-1,0);feed(r,f,30,1600);
  slot(f,2,0,0,0);feed(r,f,30,1700);
  slot(f,2,32767,32767,0);feed(r,f,30,1800);
  slot(f,2,10,1000,0);f[26]=f[27]=0;feed(r,f,30,1900);
  assert(s.rejected==5 && !s.count);
  if(!json)puts("PASS  Empty vs sparse vs 3 slots, zero velocity, signed limits, range and cell filters.");
  for(int i=1;i<30;++i) {
    Radar a;
    feed(a,vendor,i,0);feed(a,vendor,30,1);
    assert(a.snapshot().seq==1 && a.snapshot().count==1);
    Radar b;
    feed(b,vendor,i,0);feed(b,vendor+i,30-i,59);
    assert(b.snapshot().seq==1);
    Radar c;
    feed(c,vendor,i,0);feed(c,vendor+i,30-i,60);
    assert(!c.snapshot().seq);feed(c,vendor,30,61);assert(c.snapshot().seq==1);
  }
  memcpy(f,vendor,30);f[28]=0x54;
  feed(r,vendor,30,2000);feed(r,f,30,2001);
  assert(s.link==Link::Framing && !s.count && s.bad==1);
  dump(s,2010,json);
  const uint8_t junk[]={1,2,0xaa,0xaa,0xff,3,0,55,0xcc};
  feed(r,junk,sizeof(junk),2050);feed(r,vendor,30,2051);
  assert(s.count==1 && s.link==Link::Data);
  r.serialFault(2100);
  assert(s.link==Link::Serial && s.errors==1 && !s.count);
  dump(s,2101,json);
  Ms late=Ms(UINT32_MAX)-1;
  feed(r,vendor,30,late);
  assert(s.age(late+11)==11 && s.state(late+11)==Link::Data);
  assert(s.state(late-1)==Link::Stale && s.state(late+4294967296ULL)==Link::Stale);
  if(!json)puts("PASS  All partial lengths, byte-gap threshold, noise, bad tail, UART fault and 32-bit rollover.");
  for(int multi=0;multi<=1;++multi) {
    Radar a;
    Mode mode=multi?Mode::Multi:Mode::Single;
    const Snapshot& t=a.snapshot();
    uint8_t tx[14];
    assert(!a.transmit(tx,0));
    feed(a,vendor,30,30);
    assert(!a.transmit(tx,30) && a.request(mode,50) && !a.request(mode,50));
    assert(a.transmit(tx,51)==14 && !memcmp(tx,enter,14) && !a.transmit(tx,52));
    ack(a,0x90,53); assert(!a.transmit(tx,54));
    feed(a,vendor,30,55); assert(t.link==Link::Config && t.count==0);
    if (multi) dump(t,55,json);
    feed(a,ok,sizeof(ok),60);
    uint8_t target=multi?0x90:0x80;
    const uint8_t cmd[]={0xfd,0xfc,0xfb,0xfa,2,0,target,0,4,3,2,1};
    assert(a.transmit(tx,61)==12 && !memcmp(tx,cmd,12));
    ack(a,target,70);
    assert(a.transmit(tx,71)==12 && !memcmp(tx,end,12));
    ack(a,0xfe,80);
    assert(!a.busy() && !t.count && t.mode==mode && t.result==Command::Applied && t.link==Link::Restart);
    feed(a,vendor,30,90);
    assert(t.link==Link::Data && t.seq==2);
    if (multi) dump(t,93,json);
  }
  if(!json)puts("PASS  Single + multi command bytes, ACK gating, unrelated ACK, no automatic writes, fresh resume.");
  for (int stage=0;stage<3;stage++) for (int err=0;err<3;err++){
    Radar a;
    feed(a,vendor,30,0);
    assert(a.request(Mode::Multi,1));
    uint8_t tx[14];
    assert(a.transmit(tx,2));
    if(stage>=1){feed(a,ok,sizeof(ok),3);assert(a.transmit(tx,4));}
    if(stage>=2){ack(a,0x90,5);assert(a.transmit(tx,6));}
    if(!err) a.tick(800);
    else if(err==1) ack(a,stage==0?0xff:stage==1?0x90:0xfe,7,1);
    else a.serialFault(8);
    if(stage<2) {
      assert(a.transmit(tx,810)==12 && !memcmp(tx,end,12));
      ack(a,0xfe,820);
    }
    assert(!a.busy() && a.snapshot().mode==Mode::Unknown && !a.transmit(tx,830));
    assert(a.snapshot().result==(err==0?Command::Timeout:err==1?Command::Rejected:Command::Serial));
    a.tick(1821);assert(a.snapshot().state(1822)==Link::Stale);
    feed(a,vendor,30,1900);assert(a.snapshot().count==1);
    if(stage==1 && !err) dump(a.snapshot(),1910,json);
  }
  if (!json)puts("PASS  Timeout, negative ACK and serial failure in each of three stages, bounded exit and recovery.");
  {
    Controls ui;
    Snapshot fresh{};fresh.link=Link::Data;fresh.seen=true;fresh.at=0;
    auto press=[&](Key k, Ms t) {fresh.at=t;return ui.update(k,fresh,t);};
    assert(press(Key::A,100)==Mode::Unknown && ui.page==Page::Join);
    assert(press(Key::Tick,30099)==Mode::Unknown && ui.page==Page::Join);
    assert(press(Key::Tick,30100)==Mode::Unknown && ui.page==Page::Dark);
    assert(press(Key::B,31000)==Mode::Unknown && ui.page==Page::Live);
    assert(press(Key::B,32000)==Mode::Unknown && ui.page==Page::Stats);
    assert(press(Key::HoldB,34000)==Mode::Unknown && ui.page==Page::Choose);
    assert(press(Key::A,44000)==Mode::Unknown && ui.page==Page::Live);
    assert(press(Key::HoldB,47000)==Mode::Unknown);
    assert(ui.update(Key::A,fresh,48000)==Mode::Unknown && ui.page==Page::Live);
    press(Key::HoldB,51000);
    assert(press(Key::HoldB,54000)==Mode::Unknown && ui.page==Page::Live);
    press(Key::HoldB,57000);
    assert(press(Key::A,57100)==Mode::Multi && ui.page==Page::Stats);
    press(Key::HoldB,60000);
    assert(press(Key::B,60100)==Mode::Unknown && ui.choice==Mode::Single);
    assert(press(Key::A,60300)==Mode::Single);
    assert(press(Key::Tick,105300)==Mode::Unknown && ui.page==Page::Dark);
    if(!json)puts("PASS  Credential timeout, sleep/wake, mode menu, cancel, timeout and stale-at-confirm guard.");
  }
  // Arbitrary input stress with deterministic seed. Insert a verified boundary after each burst.
  Radar fuzz;
  uint32_t rnd=0x1095ac29;
  for(uint32_t k=0;k<10000;++k){
    Ms ms=1000ULL*k;
    for (int i=0;i<100;++i) {
      rnd=rnd*1664525U+1013904223U;
      fuzz.feed(uint8_t(rnd>>24),ms);
      assert(fuzz.snapshot().count<=3);
    }
    fuzz.tick(ms+80);
    feed(fuzz,vendor,30,ms+90);
    assert(fuzz.snapshot().count==1 && fuzz.snapshot().p[0].x==-782);
  }
  if(!json)puts("PASS  1,000,000 random bytes, 10,000 verified recoveries and short JSON buffer sentinels.");
}
