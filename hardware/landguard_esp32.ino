#include <WiFi.h>
#include <HTTPClient.h>
#include <TinyGPSPlus.h>
#include <HardwareSerial.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const char* WIFI_SSID="YOUR_WIFI";
const char* WIFI_PASSWORD="YOUR_PASSWORD";
const char* SERVER_URL="http://YOUR_LAPTOP_IP:5000/api/capture";

#define GPS_RX 16
#define GPS_TX 17
#define BUTTON_PIN 4
TinyGPSPlus gps; HardwareSerial gpsSerial(2);
Adafruit_SSD1306 display(128,64,&Wire,-1);
int pointNumber=0; unsigned long lastPress=0;

void msg(String a,String b=""){display.clearDisplay();display.setTextColor(SSD1306_WHITE);display.setTextSize(1);display.setCursor(0,0);display.println("LANDGUARD AI");display.println("----------------");display.println(a);display.println(b);display.display();}

void setup(){
  Serial.begin(115200); gpsSerial.begin(9600,SERIAL_8N1,GPS_RX,GPS_TX);
  pinMode(BUTTON_PIN,INPUT_PULLUP); Wire.begin(21,22); display.begin(SSD1306_SWITCHCAPVCC,0x3C);
  msg("Connecting WiFi...");
  WiFi.begin(WIFI_SSID,WIFI_PASSWORD); while(WiFi.status()!=WL_CONNECTED){delay(300);}
  msg("WiFi connected","Waiting for GPS");
}

void loop(){
  while(gpsSerial.available())gps.encode(gpsSerial.read());
  if(gps.location.isValid()){display.clearDisplay();display.setTextColor(SSD1306_WHITE);display.setTextSize(1);display.setCursor(0,0);display.println("LANDGUARD AI");display.println("GPS FIX");display.print("LAT ");display.println(gps.location.lat(),5);display.print("LON ");display.println(gps.location.lng(),5);display.print("SAT ");display.println(gps.satellites.value());display.println("Press MARK");display.display();}
  if(digitalRead(BUTTON_PIN)==LOW && millis()-lastPress>1000){
    lastPress=millis();
    if(!gps.location.isValid()){msg("GPS NOT READY","Go outdoors");delay(800);return;}
    pointNumber++; String json="{";
    json+="\"lat\":"+String(gps.location.lat(),7)+",";
    json+="\"lng\":"+String(gps.location.lng(),7)+",";
    json+="\"alt\":"+String(gps.altitude.isValid()?gps.altitude.meters():0,2)+",";
    json+="\"satellites\":"+String(gps.satellites.value())+",";
    json+="\"source\":\"ESP32-GNSS\"}";
    Serial.println(json);
    if(WiFi.status()==WL_CONNECTED){HTTPClient http;http.begin(SERVER_URL);http.addHeader("Content-Type","application/json");Serial.println(http.POST(json));http.end();}
    msg("POINT SAVED","P"+String(pointNumber));delay(1000);
  }
  delay(20);
}