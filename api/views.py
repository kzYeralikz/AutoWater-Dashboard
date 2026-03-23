# api/views.py
from rest_framework import viewsets
from .models import District, Apartment, WaterMeter, AIAnomaly
from .serializers import DistrictSerializer, ApartmentSerializer, WaterMeterSerializer, AIAnomalySerializer

class DistrictViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = District.objects.all()
    serializer_class = DistrictSerializer

class ApartmentViewSet(viewsets.ModelViewSet):
    queryset = Apartment.objects.all()
    serializer_class = ApartmentSerializer

class WaterMeterViewSet(viewsets.ModelViewSet):
    queryset = WaterMeter.objects.all()
    serializer_class = WaterMeterSerializer

class AIAnomalyViewSet(viewsets.ModelViewSet):
    queryset = AIAnomaly.objects.all()
    serializer_class = AIAnomalySerializer