# Fuel Route Optimizer API

A Django-based API that calculates optimal refueling stops for long-haul trucking routes across the USA.

## Features
- **Route Generation:** Uses LocationIQ to calculate driving directions.
- **Fuel Optimization:** Greedy algorithm selects the cheapest fuel stations near the route every 400-450 miles.
- **Visual Mapping:** Returns a static map URL with a plotted route and numbered markers.
- **Cost Analysis:** Calculates total fuel cost based on 10 MPG efficiency.

## Setup
1. Install dependencies: `pip install -r requirements.txt`
2. Add your API Key to `.env`: `LOCATION_IQ_KEY=your_key`
3. Run the server: `python manage.py runserver`
4. Endpoint: `POST /api/route/`