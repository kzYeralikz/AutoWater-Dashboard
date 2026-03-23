# api/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DistrictViewSet, ApartmentViewSet, WaterMeterViewSet, AIAnomalyViewSet

router = DefaultRouter()
router.register(r'districts', DistrictViewSet)
router.register(r'apartments', ApartmentViewSet)
router.register(r'meters', WaterMeterViewSet)
router.register(r'anomalies', AIAnomalyViewSet)

urlpatterns = [
    path('', include(router.urls)),
]