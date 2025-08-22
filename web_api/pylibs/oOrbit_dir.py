#!/usr/bin/python3.6

import math
from datetime import datetime

def to_julian(dt: datetime) -> float:
	"""datetime を Julian 日に変換"""
	year = dt.year
	month = dt.month
	day = dt.day
	hour = dt.hour
	minute = dt.minute
	second = dt.second

	if month <= 2:
		year -= 1
		month += 12

	A = year // 100
	B = 2 - A + A // 4

	jd = int(365.25 * (year + 4716)) + int(30.6001 * (month + 1)) + day + B - 1524.5
	jd += (hour + minute / 60 + second / 3600) / 24
	return jd

def gst(dt: datetime) -> float:
	jd = to_julian(dt)
	d = jd - 2451545.0
	return (280.46061837 + 360.98564736629 * d) % 360

def pos_helio(dt: datetime):
	jd = to_julian(dt)
	n = jd - 2451545.0
	L = (280.46 + 0.9856474 * n) % 360
	r = math.radians(L)
	return (math.cos(r), math.sin(r), 0)

def vec_to_azalt(lat_deg, lon_deg, dt: datetime, vec):
	lst = (gst(dt) + lon_deg) % 360
	lst_rad = math.radians(lst)
	lat_rad = math.radians(lat_deg)

	x, y, z = vec
	x_h = x * math.cos(lst_rad) + y * math.sin(lst_rad)
	y_h = -x * math.sin(lst_rad) + y * math.cos(lst_rad)
	z_h = z

	x_eq = x_h
	y_eq = y_h * math.cos(lat_rad) - z_h * math.sin(lat_rad)
	z_eq = y_h * math.sin(lat_rad) + z_h * math.cos(lat_rad)

	az = math.atan2(x_eq, y_eq)
	alt = math.asin(z_eq)

	return (math.degrees(az) % 360, math.degrees(alt))

def orbit_dir(lat, lon, t1: datetime, t2: datetime, flip=True):
	e1 = pos_helio(t1)
	e2 = pos_helio(t2)
	vec = tuple(e2[i] - e1[i] for i in range(3))

	if flip and to_julian(t2) < to_julian(t1):
		vec = tuple(-v for v in vec)

	return vec_to_azalt(lat, lon, t1, vec)
