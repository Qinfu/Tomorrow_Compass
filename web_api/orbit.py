#!/usr/bin/python3.6

import cgi
import cgitb
import json
from datetime import datetime, timedelta
import math
from pylibs.oOrbit_dir import orbit_dir

# ↓ orbit_dir 関数などここに実装（省略してますが実際には定義を含める）


# ヘッダ
print("Access-Control-Allow-Origin: *")
print("Content-Type: application/json")
print()


try:
	form = cgi.FieldStorage()
	lat = float(form.getfirst("lat"))
	lon = float(form.getfirst("lon"))
	days = int(form.getfirst("days"))

	#t1 = datetime.utcnow()
	t1 = datetime.now()
	t2 = t1 + timedelta(days=days)

	az, alt = orbit_dir(lat, lon, t1, t2)

	result = {
		"azimuth": round(az, 2),
		"altitude": round(alt, 2),
		"base_utc": t1.isoformat(),
		"target_utc": t2.isoformat(),
		"lat": lat,
		"lon": lon
	}

	print(json.dumps(result))

except Exception as e:
	import traceback
	print(json.dumps({
		"error": str(e),
		"trace": traceback.format_exc()
	}))
