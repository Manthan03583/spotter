from django.db import models

class TruckStop(models.Model):
    name = models.CharField(max_length=255, db_column='truckstop_name')
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    price = models.FloatField(db_column='retail_price')
    latitude = models.FloatField()
    longitude = models.FloatField()

    class Meta:
        db_table = 'fuel_api_truckstop' # Matches your existing table