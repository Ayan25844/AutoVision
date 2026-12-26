"""Non-diagnostic advisory calculations. Never a vehicle controller."""
from math import asin, cos, isfinite, radians, sin, sqrt

def number(value, name, low, high):
  if isinstance(value, bool) or not isinstance(value, (int, float)): raise ValueError(f"{name} must be numeric")
  value = float(value)
  if not isfinite(value) or not low <= value <= high: raise ValueError(f"{name} out of range")
  return value

def brake_comparison(start_kmh, end_kmh, observed_s, reference_s):
  start = number(start_kmh, "start_kmh", 0, 300)
  end = number(end_kmh, "end_kmh", 0, 300)
  if start <= end: raise ValueError("start_kmh must exceed end_kmh")
  observed = number(observed_s, "observed_s", 0.001, 3600)
  reference = number(reference_s, "reference_s", 0.001, 3600)
  delta = observed - reference
  return {"start_kmh": start, "end_kmh": end, "observed_s": observed, "reference_s": reference, "delta_s": delta, "delta_percent": 100 * delta / reference, "status": "longer" if delta > 0 else "not_longer"}

def zone_advisory(lat, lon, accuracy_m, speed_kmh, zone_lat, zone_lon, radius_m, limit_kmh):
  lat = number(lat, "lat", -90, 90)
  lon = number(lon, "lon", -180, 180)
  zlat = number(zone_lat, "zone_lat", -90, 90)
  zlon = number(zone_lon, "zone_lon", -180, 180)
  accuracy = number(accuracy_m, "accuracy_m", 0, 100000)
  speed = number(speed_kmh, "speed_kmh", 0, 300)
  radius = number(radius_m, "radius_m", 1, 100000)
  limit = number(limit_kmh, "limit_kmh", 1, 200)
  a = sin(radians(zlat - lat) / 2) ** 2 + cos(radians(lat)) * cos(radians(zlat)) * sin(radians(zlon - lon) / 2) ** 2
  distance = 2 * 6371000 * asin(sqrt(min(1, max(0, a))))
  state = "inside" if distance + accuracy <= radius else ("outside" if distance - accuracy > radius else "uncertain")
  return {"distance_m": distance, "state": state, "limit_kmh": limit if state == "inside" else None, "above_limit": speed > limit if state == "inside" else None}
  
