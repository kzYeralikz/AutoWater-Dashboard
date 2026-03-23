# api/serializers.py
from rest_framework import serializers
from .models import District, Apartment, WaterMeter, AIAnomaly

class AIAnomalySerializer(serializers.ModelSerializer):
    class Meta:
        model = AIAnomaly
        fields = '__all__'

class WaterMeterSerializer(serializers.ModelSerializer):
    class Meta:
        model = WaterMeter
        fields = '__all__'

class ApartmentSerializer(serializers.ModelSerializer):
    meter = WaterMeterSerializer(read_only=True)
    
    class Meta:
        model = Apartment
        fields = '__all__'

class DistrictSerializer(serializers.ModelSerializer):
    class Meta:
        model = District
        fields = '__all__'