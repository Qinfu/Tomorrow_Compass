import os, sys, io
import M5
from M5 import *
from machine import Pin, SoftI2C
from hardware import RTC
from hardware import PWM
from hardware import Pin
import ntptime,time
import ssd1306

from machine import SoftI2C, Pin

i2c = SoftI2C(sda=Pin(15), scl=Pin(13))  # あなたのピンに合わせて
devices = i2c.scan()

if devices:
    print("I2C devices found:", [hex(d) for d in devices])
else:
    print("No I2C devices found")