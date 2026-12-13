#include <Arduino.h>
#include <WiFi.h>
#include <WebServer.h>
#include <M5Unified.h>
#include <esp_system.h>
#include "radar.h"
#include "phone.h"

WebServer http(80);
QueueHandle_t latest;
char ssid[22], password[13];
bool lit=false;
uint32_t shownAt=0;
constexpr uint32_t staleMs=1250;
void receiveRadar(void*) {
  Decoder decode;
  Snapshot frame{};
  while(true) {
    for(int i=0;i<512 && Serial2.available();i++){
      int c=Serial2.read();
      if(c>=0 && decode.push(uint8_t(c),frame)) {
        frame.time=millis();
        xQueueOverwrite(latest,&frame);
      }
    }
    vTaskDelay(pdMS_TO_TICKS(2));
  }
}
void noStore() {
  http.sendHeader("Cache-Control","no-store");
  http.sendHeader("X-Content-Type-Options","nosniff");
  http.sendHeader("X-Frame-Options","DENY");
  http.sendHeader("Referrer-Policy","no-referrer");
  http.sendHeader("Content-Security-Policy","default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'");
}
void state() {
  Snapshot frame{};
  bool have=xQueuePeek(latest,&frame,0)==pdTRUE;
  auto age=millis()-frame.time;
  bool ok=have && age<staleMs;
  static uint32_t measuredAt=0;
  static int mv=0;
  if(!measuredAt || millis()-measuredAt>=5000){
    mv=M5.Power.getBatteryVoltage();
    measuredAt=millis();
  }
  char output[384];
  int n=snprintf(output,sizeof(output),"{\"ok\":%s,\"age\":%lu,\"frame\":%lu,\"mv\":%d,\"targets\":[",ok?"true":"false",(unsigned long)age,(unsigned long)frame.time,mv);
  for(uint8_t i=0;ok && i<frame.count;++i) {
    auto p=frame.target[i];
    n+=snprintf(output+n,sizeof(output)-n,"%s[%u,%d,%d,%d]",i?",":"",unsigned(p.slot),int(p.x),int(p.y),int(p.speed));
  }
  strcpy(output+n,"]}");
  noStore();
  http.send(200,"application/json",output);
}
void displayNetwork(){
  auto &d=M5.Display;
  d.fillScreen(TFT_BLACK);
  d.setTextSize(2);
  d.setTextColor(TFT_CYAN);
  d.setCursor(5,6); d.print(ssid);
  d.setTextColor(TFT_WHITE);
  d.setCursor(5,36);d.print(password);
  d.setTextColor(TFT_YELLOW);
  d.setCursor(5,65);d.print("192.168.4.1");
  d.setTextSize(1);
  d.setTextColor(TFT_WHITE);
  d.setCursor(6,101);d.print("Join Wi-Fi, then open in browser");
  d.setCursor(6,116);d.print("Press A to show again");
  d.setBrightness(85);
  shownAt=millis();lit=true;
}
void fail(const char *reason) {
  M5.Display.setBrightness(90);
  M5.Display.setCursor(3,20);
  M5.Display.print(reason);
  while(true)delay(100);
}
#include "channel.h"
void setup(){
  pinMode(4,OUTPUT); digitalWrite(4,HIGH); // StickC-Plus2 power hold
  auto cfg=M5.config();
  cfg.internal_imu=false; cfg.internal_rtc=false;
  cfg.external_imu=false; cfg.external_rtc=false;
  cfg.internal_spk=false;
  M5.begin(cfg);
  digitalWrite(4,HIGH);
  M5.Display.setRotation(1);
  latest=xQueueCreate(1,sizeof(Snapshot));
  if(!latest) fail("Memory error");
  Serial2.setRxBufferSize(2048);
  Serial2.begin(256000,SERIAL_8N1,32,33);
  if(xTaskCreate(receiveRadar,"Rd03",4096,nullptr,2,nullptr)!=pdPASS)fail("UART task error");
  WiFi.persistent(false);
  if(!WiFi.mode(WIFI_AP))fail("Radio error");
  snprintf(ssid,sizeof(ssid),"T-Lab-%04X",unsigned(ESP.getEfuseMac()>>32)&0xffff);
  const char alphabet[]="ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
  for(int i=0;i<12;++i)password[i]=alphabet[esp_random()&31];
  password[12]=0;
  IPAddress ip(192,168,4,1);
  if(!WiFi.softAPConfig(ip,ip,IPAddress(255,255,255,0)) || !WiFi.softAP(ssid,password,1,false,1))
    fail("Wi-Fi startup failed");
  http.on("/",HTTP_GET,[](){noStore();http.send_P(200,"text/html; charset=utf-8",PHONE);});
  http.on("/state",HTTP_GET,state);
  http.onNotFound([](){http.send(404,"text/plain","Missing");});
  startChannel();
  http.begin();
  displayNetwork();
}
void loop(){
  M5.update();
  if(M5.BtnA.wasPressed())displayNetwork();
  if(lit && millis()-shownAt>45000){M5.Display.fillScreen(TFT_BLACK);M5.Display.setBrightness(0);lit=false;}
  http.handleClient();
  delay(2);
}

