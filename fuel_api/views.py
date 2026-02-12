import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .services import get_route_data, find_optimal_stops
from django.conf import settings

import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from .services import get_route_data, find_optimal_stops

@csrf_exempt
def route_view(request):
    try:
        data = json.loads(request.body)
        start_loc = data.get('start_location')
        end_loc = data.get('end_location')

        coords, distance = get_route_data(start_loc, end_loc)
        stops, total_cost = find_optimal_stops(coords, distance)
        
        # 1. Path Line (sampled for URL length)
        sample = max(1, len(coords) // 120)
        path_str = "path=weight:3|color:blue|" + "|".join([f"{c[1]},{c[0]}" for c in coords[::sample]])

        # 2. Start/End Markers
        start_m = f"markers=icon:large-green-cutout|{coords[0][1]},{coords[0][0]}"
        end_m = f"markers=icon:large-gold-cutout|{coords[-1][1]},{coords[-1][0]}"

        # 3. Numbered Fuel Markers (LocationIQ indexed icons)
        fuel_m_list = []
        for i, s in enumerate(stops):
            # LocationIQ uses 'large-red-1', 'large-red-2' etc for labels
            idx = (i % 20) + 1 
            fuel_m_list.append(f"markers=icon:large-red-{idx}|{s.latitude},{s.longitude}")
        
        fuel_str = "&".join(fuel_m_list)

        map_url = f"https://maps.locationiq.com/v3/staticmap?key={settings.LOCATION_IQ_KEY}&size=600x400&{path_str}&{start_m}&{end_m}&{fuel_str}"

        return JsonResponse({
            "total_distance_miles": round(distance, 2),
            "total_fuel_cost_usd": round(total_cost, 2),
            "map_url": map_url,
            "fuel_stops": [{"label": i+1, "name": s.name, "price": s.price, "city": s.city} for i, s in enumerate(stops)]
        })
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)