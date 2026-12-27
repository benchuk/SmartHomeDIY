// Runs the real StatusLed state machine on the host and dumps the LED colour every 20 ms (50 fps)
#include "Adafruit_NeoPixel.h"
#include "../../firmware/IR360_StatusLED/StatusLed.h"
#include <string.h>
uint32_t g_ms=0;
struct Ev { uint32_t ms; char c; };
static const char* names[]={"BOOT","STANDBY","IR RECEIVE","IR TRANSMIT","LEARN MODE","ERROR"};
void run(const char* seq, uint32_t total, const Ev* ev, int nev, LedState start, FILE* f){
  struct Probe: public StatusLed { uint32_t col(){ return ((Adafruit_NeoPixel*)this)->c; } };
  StatusLed L; g_ms=0; L.begin(); L.set(start); int k=0;
  for(g_ms=0; g_ms<=total; g_ms+=10){
    while(k<nev && ev[k].ms<=g_ms){ char c=ev[k].c;
      if(c=='r')L.irReceived(); if(c=='t')L.irTransmitStart(); if(c=='T')L.irTransmitEnd();
      if(c=='l')L.learn(true); if(c=='e')L.error(); if(c=='b')L.set(LedState::Boot); if(c=='s')L.set(LedState::Standby); k++; }
    L.update();
    if(g_ms%20==0){ uint32_t c=*(uint32_t*)&L; (void)c;
      Adafruit_NeoPixel* p=(Adafruit_NeoPixel*)&L; uint32_t v=p->c;
      fprintf(f,"%s,%.3f,%u,%u,%u,%s\n",seq,g_ms/1000.0,(v>>16)&255,(v>>8)&255,v&255,names[(int)L.get()]); }
  }
}
int main(){
  FILE* f=fopen("led_timeline.csv","w"); fprintf(f,"sequence,t,r,g,b,state\n");
  Ev none[]={{0,0}};
  run("boot",3000,none,0,LedState::Boot,f);
  run("standby",8000,none,0,LedState::Standby,f);
  Ev rx[]={{800,'r'},{2300,'r'}}; run("ir_receive",3800,rx,2,LedState::Standby,f);
  Ev tx[]={{600,'t'},{2100,'T'}}; run("ir_transmit",3400,tx,2,LedState::Standby,f);
  run("learn",4800,none,0,LedState::Learn,f);
  run("error",3400,none,0,LedState::Error,f);
  Ev demo[]={{0,'b'},{6500,'r'},{8000,'r'},{9500,'t'},{11000,'T'},{12500,'l'},{17300,'e'},{20700,'s'}};
  run("demo",24000,demo,8,LedState::Boot,f);
  fclose(f); return 0;
}
