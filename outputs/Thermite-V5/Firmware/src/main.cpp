// Thermite V5 | M5StickC-Plus2 K016-P2 + Rd-03D_V2
#include <Arduino.h>
#include <M5Unified.h>
#include <bootloader_random.h>
#include <esp_random.h>
#include <esp_timer.h>
#include <esp_http_server.h>
#include <esp_wifi.h>
#include <esp_netif.h>
#include <esp_event.h>
#include <driver/uart.h>
#include "display.h"
#include "phone.h"
using namespace thermite;

namespace {
const uart_port_t PORT = UART_NUM_2;
QueueHandle_t frames, commands, events, power;
char ssid[20], password[13];
bool radioReady=false;
Controls controls;
M5Canvas screen(&M5.Display);
Ms clockMs() { return Ms(esp_timer_get_time())/1000; }

void uartReader(void*) {
  Radar radar;
  uint8_t chunk[192];
  uart_event_t ev;
  // This task alone owns the decoder and the serial port. A single-slot
  // mailbox gives HTTP and LCD a consistent snapshot without a data backlog.
  Ms last=clockMs();
  for(;;) {
    bool received=xQueueReceive(events,&ev,pdMS_TO_TICKS(5))==pdTRUE;
    Ms now=clockMs();
    bool fault=(now-last > 250);
    last=now;
    if(received && !fault) {
      if(ev.type==UART_DATA) {
        size_t left=ev.size;
        while(left && !fault) {
          size_t k=left<sizeof(chunk)?left:sizeof(chunk);
          int got=uart_read_bytes(PORT,chunk,k,0);
          if(got<=0) {fault=true;break;}
          for(int i=0;i<got;++i) radar.feed(chunk[i],now);
          left-=size_t(got);
        }
      } else if(ev.type==UART_BUFFER_FULL || ev.type==UART_FIFO_OVF ||
                ev.type==UART_FRAME_ERR || ev.type==UART_PARITY_ERR ||
                ev.type==UART_BREAK) fault=true;
    }
    if(fault) {
      uart_flush_input(PORT);
      xQueueReset(events);
      radar.serialFault(now);
    }
    radar.tick(now);
    Mode request;
    if(xQueueReceive(commands,&request,0)==pdTRUE) radar.request(request,now);
    uint8_t tx[14];
    size_t count=radar.transmit(tx,now);
    if(count && uart_write_bytes(PORT,tx,count)!=int(count)) radar.serialFault(now);
    xQueueOverwrite(frames,&radar.snapshot());
  }
}
bool startRadar() {
  uart_config_t cfg{};
  cfg.baud_rate=256000;
  cfg.data_bits=UART_DATA_8_BITS;
  cfg.parity=UART_PARITY_DISABLE;
  cfg.stop_bits=UART_STOP_BITS_1;
  cfg.flow_ctrl=UART_HW_FLOWCTRL_DISABLE;
  cfg.source_clk=UART_SCLK_APB;
  return uart_param_config(PORT,&cfg)==ESP_OK &&
    uart_set_pin(PORT,33,32,UART_PIN_NO_CHANGE,UART_PIN_NO_CHANGE)==ESP_OK &&
    uart_driver_install(PORT,2048,0,24,&events,0)==ESP_OK &&
    uart_set_rx_timeout(PORT,3)==ESP_OK &&
    xTaskCreate(uartReader,"Rd03",4096,nullptr,3,nullptr)==pdPASS;
}
void credentials() {
  // Called before M5 peripherals, ADC, I2S or Wi-Fi startup.
  uint8_t secret[14];
  bootloader_random_enable();
  esp_fill_random(secret,sizeof(secret));
  bootloader_random_disable();
  snprintf(ssid,sizeof(ssid),"Thermite-%02X%02X",unsigned(secret[12]),unsigned(secret[13]));
  const char alphabet[]="ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
  static_assert(sizeof(alphabet)==33,"32 symbols required");
  for(int i=0;i<12;++i)password[i]=alphabet[secret[i]&31];
  password[12]=0;
}
esp_err_t headers(httpd_req_t* r,const char* type) {
  if(httpd_resp_set_type(r,type)!=ESP_OK ||
     httpd_resp_set_hdr(r,"Cache-Control","no-store, max-age=0")!=ESP_OK ||
     httpd_resp_set_hdr(r,"X-Content-Type-Options","nosniff")!=ESP_OK ||
     httpd_resp_set_hdr(r,"X-Frame-Options","DENY")!=ESP_OK ||
     httpd_resp_set_hdr(r,"Referrer-Policy","no-referrer")!=ESP_OK ||
     httpd_resp_set_hdr(r,"Content-Security-Policy",
       "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; "
       "connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")!=ESP_OK) return ESP_FAIL;
  return ESP_OK;
}
esp_err_t indexPage(httpd_req_t* r) {
  if(headers(r,"text/html; charset=utf-8")!=ESP_OK) return ESP_FAIL;
  return httpd_resp_send(r,PHONE,sizeof(PHONE)-1);
}
esp_err_t statePage(httpd_req_t* r) {
  Snapshot s{};
  int mv=0;
  xQueuePeek(frames,&s,0);
  xQueuePeek(power,&mv,0);
  char data[512];
  size_t n=serialize(s,clockMs(),mv,data,sizeof(data));
  if (!n || headers(r,"application/json")!=ESP_OK) return ESP_FAIL;
  return httpd_resp_send(r,data,n);
}
bool startPhone() {
  if(esp_netif_init()!=ESP_OK) return false;
  esp_err_t rc=esp_event_loop_create_default();
  if(rc!=ESP_OK && rc!=ESP_ERR_INVALID_STATE) return false;
  esp_netif_t* ap=esp_netif_create_default_wifi_ap();
  if(!ap) return false;
  wifi_init_config_t init=WIFI_INIT_CONFIG_DEFAULT();
  init.nvs_enable=0;
  if(esp_wifi_init(&init)!=ESP_OK || esp_wifi_set_storage(WIFI_STORAGE_RAM)!=ESP_OK ||
     esp_wifi_set_mode(WIFI_MODE_AP)!=ESP_OK) return false;
  wifi_config_t config{};
  memcpy(config.ap.ssid,ssid,strlen(ssid)+1);
  memcpy(config.ap.password,password,strlen(password)+1);
  config.ap.ssid_len=strlen(ssid);
  config.ap.channel=1;
  config.ap.authmode=WIFI_AUTH_WPA2_PSK;
  config.ap.max_connection=1;
  config.ap.beacon_interval=100;
  config.ap.pairwise_cipher=WIFI_CIPHER_TYPE_CCMP;
  if(esp_wifi_set_config(WIFI_IF_AP,&config)!=ESP_OK || esp_wifi_start()!=ESP_OK) return false;
  httpd_config_t cfg=HTTPD_DEFAULT_CONFIG();
  cfg.stack_size=6144;
  cfg.lru_purge_enable=true;
  cfg.max_open_sockets=4;
  cfg.max_resp_headers=8;
  cfg.recv_wait_timeout=2;
  cfg.send_wait_timeout=2;
  httpd_handle_t server=nullptr;
  httpd_uri_t home{}, state{};
  home.uri="/";home.method=HTTP_GET;home.handler=indexPage;
  state.uri="/state";state.method=HTTP_GET;state.handler=statePage;
  if(httpd_start(&server,&cfg)!=ESP_OK ||
     httpd_register_uri_handler(server,&home)!=ESP_OK ||
     httpd_register_uri_handler(server,&state)!=ESP_OK) {
    if(server) httpd_stop(server);
    esp_wifi_stop();
    return false;
  }
  return true;
}
void render(const Snapshot& s, Ms now, int mv) {
  if(controls.page==Page::Dark) {
    M5.Display.setBrightness(0);
    M5.Display.fillScreen(TFT_BLACK);
    return;
  }
  thermite::Display<M5Canvas> ui{screen};
  ui.draw(s,now,mv,controls,radioReady,ssid,password);
  screen.pushSprite(0,0);
  M5.Display.setBrightness(controls.page==Page::Join?130:75);
}
void fatal(const char* msg) {
  M5.Display.fillScreen(TFT_BLACK);
  M5.Display.setBrightness(85);
  M5.Display.setTextColor(TFT_YELLOW);
  M5.Display.setCursor(4,10);
  M5.Display.print(msg);
  for(;;) delay(200);
}
} // namespace

void setup() {
  pinMode(4,OUTPUT);
  digitalWrite(4,HIGH); // K016-P2 HOLD
  credentials();
  auto cfg=M5.config();
  cfg.fallback_board=m5::board_t::board_M5StickCPlus2;
  cfg.internal_imu=false;
  cfg.internal_rtc=false;
  cfg.external_imu=false;
  cfg.external_rtc=false;
  cfg.internal_spk=false;
  cfg.internal_mic=false;
  M5.begin(cfg);
  digitalWrite(4,HIGH);
  M5.BtnB.setHoldThresh(2000);
  M5.Display.setRotation(0);
  M5.Display.setBrightness(0);
  screen.setColorDepth(16);
  if(!screen.createSprite(135,240)) fatal("Screen memory");
  frames=xQueueCreate(1,sizeof(Snapshot));
  commands=xQueueCreate(1,sizeof(Mode));
  power=xQueueCreate(1,sizeof(int));
  if(!frames || !commands || !power) fatal("Queue memory");
  if(!startRadar()) fatal("Radar port error");
  radioReady=startPhone();
  controls.show(Page::Live,clockMs());
}
void loop() {
  static int mv=0;
  static Ms readAt=0, drawAt=0;
  static Page last=Page::Dark;
  static Link previous=Link::Wait;
  M5.update();
  Snapshot s{};
  xQueuePeek(frames,&s,0);
  Ms now=clockMs();
  if(!readAt || now-readAt>=5000) {
    mv=M5.Power.getBatteryVoltage();
    xQueueOverwrite(power,&mv);
    readAt=now;
  }
  Key key=M5.BtnB.wasHold()?Key::HoldB:M5.BtnB.wasClicked()?Key::B:
    (M5.BtnA.wasClicked() && !M5.BtnB.isPressed())?Key::A:Key::Tick;
  Mode request=controls.update(key,s,now);
  if(request!=Mode::Unknown) xQueueOverwrite(commands,&request);
  bool live=controls.page==Page::Stats || controls.page==Page::Live;
  if(last!=controls.page || key!=Key::Tick ||
    (live && (now-drawAt>=200 || previous!=s.state(now)))) {
    render(s,now,mv);
    drawAt=now;
    last=controls.page;
    previous=s.state(now);
  }
  delay(5);
}
