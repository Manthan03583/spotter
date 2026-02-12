import math
import requests
from django.conf import settings
from .models import TruckStop

def get_haversine_distance(lat1, lon1, lat2, lon2):
    R = 3958.8 # Miles
    dlat, dlon = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

def get_route_data(start, end):
    # Geocoding
    def geocode(loc):
        url = "https://us1.locationiq.com/v1/search.php"
        r = requests.get(url, params={'key': settings.LOCATION_IQ_KEY, 'q': loc, 'format': 'json', 'limit': 1})
        r.raise_for_status()
        return float(r.json()[0]['lat']), float(r.json()[0]['lon'])

    s_lat, s_lon = geocode(start)
    e_lat, e_lon = geocode(end)

    # Routing
    route_url = f"https://us1.locationiq.com/v1/directions/driving/{s_lon},{s_lat};{e_lon},{e_lat}"
    res = requests.get(route_url, params={'key': settings.LOCATION_IQ_KEY, 'geometries': 'geojson', 'overview': 'full'})
    res.raise_for_status()
    data = res.json()['routes'][0]
    return data['geometry']['coordinates'], data['distance'] / 1609.34

def find_optimal_stops(coords, total_distance):
    # Get all stops in a bounding box for performance
    lats, lons = [c[1] for c in coords], [c[0] for c in coords]
    nearby_stops = list(TruckStop.objects.filter(
        latitude__range=(min(lats)-0.2, max(lats)+0.2),
        longitude__range=(min(lons)-0.2, max(lons)+0.2)
    ))

    stops_to_make = []
    miles_since_last_fill = 0
    # Check the route in ~10 mile increments
    step = max(1, len(coords) // int(total_distance / 10))

    for i in range(0, len(coords), step):
        miles_since_last_fill += 10
        
        # Refuel if we've traveled 420 miles (safety buffer for 500-mile range)
        if miles_since_last_fill >= 420:
            curr_lon, curr_lat = coords[i]
            # Find cheapest stop within 10 miles of this point on the highway
            best_stop = None
            for stop in nearby_stops:
                d = get_haversine_distance(curr_lat, curr_lon, stop.latitude, stop.longitude)
                if d <= 10:
                    if not best_stop or stop.price < best_stop.price:
                        best_stop = stop
            
            if best_stop:
                stops_to_make.append(best_stop)
                miles_since_last_fill = 0

    total_gallons = total_distance / 10
    avg_price = sum(s.price for s in stops_to_make)/len(stops_to_make) if stops_to_make else 3.50
    return stops_to_make, total_gallons * avg_price