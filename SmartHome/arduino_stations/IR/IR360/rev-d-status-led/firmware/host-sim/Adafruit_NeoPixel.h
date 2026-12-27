// Host-side stubs so StatusLed.h can be compiled and run on Linux (simulation / unit test only)
#pragma once
#include <stdint.h>
#include <math.h>
#include <stdio.h>
#ifndef PI
#define PI 3.14159265358979f
#endif
template<class T,class A,class B> T constrain(T x, A lo, B hi){ return x<lo?lo:(x>hi?hi:x); }
extern uint32_t g_ms; inline uint32_t millis(){ return g_ms; }
#define NEO_GRB 0
#define NEO_KHZ800 0
struct Adafruit_NeoPixel {
  uint32_t c=0; Adafruit_NeoPixel(int,int,int){}
  void begin(){} void clear(){c=0;} void show(){}
  static uint32_t Color(uint8_t r,uint8_t g,uint8_t b){ return ((uint32_t)r<<16)|((uint32_t)g<<8)|b; }
  void setPixelColor(int,uint32_t v){ c=v; }
};
