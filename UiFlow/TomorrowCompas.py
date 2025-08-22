import os, sys, io
import M5
from M5 import *
import time
import math
import requests2

from orbit_dir import orbit_dir
import utime

from hardware import PWM
from hardware import Pin
from hardware import RTC
from machine import Pin, SoftI2C
import ssd1306


http_req = None
pState = 0;

#モーター変数
pwmB1 = None
pwmB2 = None
pDigCenter = [135,180];
pMaxDuty = 65535;

pOLED = None


'''// Script for API //'''
def dfGetCoordinate():
  global http_req
  http_req = requests2.get('http://ip-api.com/json', headers={'Content-Type': 'application/json'})
  return http_req.json()

'''// Script for Servo //'''
#B01モーター　角度（-45〜225°）
def dfGetB1Dig(xAngle):
  global pMaxDuty,pDigCenter
  a = 1.234e-5
  b = 0.0333
  c = 3.0
  xAngle = xAngle + pDigCenter[0]
  xDuty = a * xAngle**2 + b * xAngle + c
  xDig_u16 = int((xDuty / 100) * pMaxDuty)
  return xDig_u16

#B02モーター　角度（0～360°）
def dfGetB2Dig(xAngle):
  global pMaxDuty,pDigCenter
  xAngle = xAngle + pDigCenter[1]
  xDuty = max(0, min(360, xAngle))
  xDuty = 2.5 + xDuty * (2000/360) * 0.005
  xDig_u16 = int((xDuty / 100) * pMaxDuty)
  return xDig_u16

def dfMoveServo(xVals):
  global pwmB1,pwmB2

  xPer1 = dfGetB1Dig(xVals[0])
  pwmB1.duty_u16(xPer1)

  xPer2 = dfGetB2Dig(xVals[1])
  pwmB2.duty_u16(xPer2)

  print("Move Servo: "+ str(xPer1) + "=" + str(xPer2))


'''// Play Tone //'''
def dfPlayTone():
  xScore = [349, 349, 392, 440, 5, 349, 1, 294, 1, 247, 1, 330, 10]
  Speaker.setVolumePercentage(1)
  for k in xScore:
    if k < 100:
      time.sleep_ms((k * 100))
    else:
      Speaker.tone(k * 10, 300)
      time.sleep_ms(300)


'''// OLED //'''
def dfShowOLED(xStrArray):
  global pOLED

  if pOLED is None:
    i2c = SoftI2C(scl=Pin(13), sda=Pin(15))
    pOLED = ssd1306.SSD1306_I2C(128, 64, i2c)

  pOLED.fill(0)
  xYpos = 0
  for xTxt in xStrArray:
    pOLED.text(xTxt, 0, xYpos)
    xYpos += 13
  pOLED.show()



'''// 日付計算 //'''
def fsShift_date(xDays):
  now = utime.time()
  future = now + (xDays * 24 * 60 * 60) + (18 * 60 * 60) # x日分の秒を加算。なぜか18時間ずれるのでそれも足す
  return utime.localtime(future)  # 構造化された日時 (年, 月, 日, 時, 分, 秒, 曜日, 年内日数)


def dfFacetoTomorrow():
  xPoint = dfGetCoordinate()
  print(xPoint)

  dfPlayTone()

  t1 = fsShift_date(0)
  t2 = fsShift_date(1)
  print(t1[:6], t2[:6])

  Az, Alt = orbit_dir(xPoint['lat'], xPoint['lon'],t1[:6],t2[:6]) # 仰角、包囲角

  print(Az, Alt)
  #Az = round(Az)
  #Al = round(Alt)
  dfMoveServo([Alt,Az])

  dfShowOLED([
    f"lat:{xPoint['lat']}",
    f"lon:{xPoint['lon']}",
    f"{t2[0]}-{t2[1]}-{t2[2]} {t2[3]}:{t2[4]}",
    f"alt:{Alt}",
    f"az:{Az}"
  ])


def btnA_wasClicked_event(state):
  global http_req, pState
  Speaker.setVolumePercentage(1)
  Speaker.tone(2000, 100)
  if pState == 0:
    dfShowOLED(["Which direction","does tomorrow","lie?"])
    dfFacetoTomorrow()
    pState = 1
  else:
    dfShowOLED(["Compas Reset"])
    dfMoveServo([-90,0])
    pState = 0


def setup():
  global http_req, pState,pOLED
  global pwmB1,pwmB2

  M5.begin()
  BtnA.setCallback(type=BtnA.CB_TYPE.WAS_CLICKED, cb=btnA_wasClicked_event)

  pState = 0

  #Servo Setting
  pwmB1 = PWM(Pin(1), freq=50, duty_u16=32768)
  pwmB2 = PWM(Pin(3), freq=50, duty_u16=32768)
  dfMoveServo([-90,0])

  dfShowOLED(["Please face","this device","to the north"])


def loop():
  M5.update()


if __name__ == '__main__':
  try:
    setup()
    while True:
      loop()
  except (Exception, KeyboardInterrupt) as e:
    try:
      from utility import print_error_msg
      print_error_msg(e)
    except ImportError:
      print("please update to latest firmware")
