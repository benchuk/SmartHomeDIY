#include "Adafruit_NeoPixel.h"
#include "../../firmware/IR360_StatusLED/StatusLed.h"
uint32_t g_ms=0;
struct Ev { uint32_t ms; char c; };
static const char* names[]={"BOOT","STANDBY","IR RECEIVE","IR TRANSMIT","LEARN MODE","ERROR"};
void run(const char* seq, uint32_t total, const Ev* ev, int nev, LedState start, FILE* f){
  StatusLed L; g_ms=0; L.begin(); L.set(start); int k=0;
  for(g_ms=0; g_ms<=total; g_ms+=10){
    while(k<nev && ev[k].ms<=g_ms){ char c=ev[k].c;
      if(c=='r'){L.irReceived();} if(c=='t'){L.irTransmitStart();} if(c=='T'){L.irTransmitEnd();}
      if(c=='l'){L.learn(true);} if(c=='e'){L.error();} if(c=='b'){L.set(LedState::Boot);} if(c=='s'){L.set(LedState::Standby);} k++; }
    L.update();
    if(g_ms%20==0){ Adafruit_NeoPixel* p=(Adafruit_NeoPixel*)&L; uint32_t v=p->c;
      fprintf(f,"%s,%.3f,%u,%u,%u,%s\n",seq,g_ms/1000.0,(v>>16)&255,(v>>8)&255,v&255,names[(int)L.get()]); }
  }
}
int main(){
  FILE* f=fopen("led_timeline_clips.csv","w"); fprintf(f,"sequence,t,r,g,b,state\n");
  // transmit clip: breathing -> burst 1.5 s -> breathing -> short burst 0.9 s -> breathing (12 s)
  Ev tx[]={{3200,'t'},{4700,'T'},{8200,'t'},{9100,'T'}};
  run("tx_clip",12000,tx,4,LedState::Standby,f);
  Ev boot[]={{0,'b'}}; run("boot_clip",6000,boot,1,LedState::Boot,f);
  Ev rx[]={{3000,'r'},{5200,'r'}}; run("rx_clip",9000,rx,2,LedState::Standby,f);
  Ev ln[]={{2500,'l'},{7500,'s'}}; run("learn_clip",10500,ln,2,LedState::Standby,f);
  Ev er[]={{2500,'e'},{7600,'s'}}; run("error_clip",10500,er,2,LedState::Standby,f);
  Ev demo[]={{0,'b'},{6000,'r'},{7600,'r'},{9200,'t'},{11000,'T'},{12500,'l'},{16800,'e'},{20200,'s'}};
  run("demo_clip",24000,demo,8,LedState::Boot,f);
  fclose(f); return 0;
}
