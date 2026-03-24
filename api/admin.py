from django.contrib import admin
from .models import District, Apartment, WaterMeter, AIAnomaly

# Регистрируем наши модели, чтобы они появились в админке
admin.site.register(District)
admin.site.register(Apartment)
admin.site.register(WaterMeter)
admin.site.register(AIAnomaly)