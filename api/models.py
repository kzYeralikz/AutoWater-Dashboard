# api/models.py
from django.db import models

class District(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название района")

    def __str__(self):
        return self.name

class Apartment(models.Model):
    district = models.ForeignKey(District, on_delete=models.CASCADE, related_name='apartments')
    address = models.CharField(max_length=255)
    owner_name = models.CharField(max_length=255)
    # НОВОЕ ПОЛЕ:
    phone_number = models.CharField(max_length=20, unique=True, null=True, blank=True)
    has_debt = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.address} ({self.owner_name})"

class WaterMeter(models.Model):
    apartment = models.OneToOneField(Apartment, on_delete=models.CASCADE, related_name='meter')
    serial_number = models.CharField(max_length=100, unique=True)
    is_online = models.BooleanField(default=True)
    current_reading = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, verbose_name="Текущие показания")

    def __str__(self):
        return f"Счетчик {self.serial_number}"

class AIAnomaly(models.Model):
    meter = models.ForeignKey(WaterMeter, on_delete=models.CASCADE, related_name='anomalies')
    risk_level = models.CharField(max_length=20, choices=[('critical', 'Критично'), ('warning', 'Внимание')])
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Аномалия: {self.meter.serial_number}"