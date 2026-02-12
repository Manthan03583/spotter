import csv
from django.core.management.base import BaseCommand
from fuel_api.models import TruckStop

class Command(BaseCommand):
    def handle(self, *args, **options):
        
        stops = []
        with open('fuel-prices-for-be-assessment.csv', 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                stops.append(TruckStop(
                    opis_id=row['OPIS Truckstop ID'],
                    name=row['Truckstop Name'],
                    address=row['Address'],
                    city=row['City'],
                    state=row['State'],
                    price=row['Retail Price'],
                ))
        TruckStop.objects.bulk_create(stops, ignore_conflicts=True)
        self.stdout.write(self.style.SUCCESS('Data Imported'))