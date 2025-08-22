from pylibs.oOrbit_dir import orbit_dir
from datetime import datetime,timedelta
import requests


def fsShift_date(days: int) -> datetime:
	return datetime.now() + timedelta(days=days)

def fsGetOrbit(xDays: int):
	response = requests.get('http://ip-api.com/json')
	data = response.json()
	
	t1 = fsShift_date(0)
	t2 = fsShift_date(xDays)

	az, alt = orbit_dir(data['lat'], data['lon'], t1, t2)

	xRes = {
		'_lat':data['lat'],# 緯度
		'_lon':data['lon'], # 経度
		'_timezone':data['timezone'],
		'_az':az,
		'_alt':alt   
	}

	return xRes


xResData = fsGetOrbit(2)
print(f"緯度: {xResData['_lat']}, 経度: {xResData['_lon']}")
print(f"タイムゾーン: {xResData['_timezone']}")
print(f"地球公転ベクトルの方位角:{xResData['_az']:.2f}°")
print(f"地球公転ベクトルの仰角:{xResData['_alt']:.2f}°")
