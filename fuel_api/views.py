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

        # Get routing data from services
        coords, distance = get_route_data(start_loc, end_loc)
        stops, total_cost = find_optimal_stops(coords, distance)

        api_key = settings.LOCATION_IQ_KEY
        
        # Path Line (sampling for URL length safety)
        sample = max(1, len(coords) // 120)
        path_str = "path=weight:3|color:blue|" + "|".join([f"{c[1]},{c[0]}" for c in coords[::sample]])

        # Start and End Markers (Green for Start, Orange for End)
        start_m = f"markers=icon:green-l|label:S|{coords[0][1]},{coords[0][0]}"
        end_m = f"markers=icon:orange-l|label:E|{coords[-1][1]},{coords[-1][0]}"

        # Numbered Fuel Markers
        fuel_m_list = []
        for i, s in enumerate(stops):
            label = str(i + 1) if i < 9 else chr(65 + (i - 9))
            fuel_m_list.append(f"markers=icon:red-l|label:{label}|{s.latitude},{s.longitude}")
        
        fuel_str = "&".join(fuel_m_list)

        # URL making with all components
        map_url = (
            f"https://maps.locationiq.com/v3/staticmap?key={api_key}"
            f"&size=600x400&{path_str}&{start_m}&{end_m}&{fuel_str}"
        )

        return JsonResponse({
            "total_distance_miles": round(distance, 2),
            "total_fuel_cost_usd": round(total_cost, 2),
            "map_url": map_url,
            "fuel_stops": [
                {"label": str(i+1) if i < 9 else chr(65+(i-9)), 
                 "name": s.name, 
                 "price": s.price, 
                 "city": s.city} 
                for i, s in enumerate(stops)
            ]
        })
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)