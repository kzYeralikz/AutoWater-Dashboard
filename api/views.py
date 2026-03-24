from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
import random
from .models import District, Apartment, WaterMeter, AIAnomaly
from .serializers import DistrictSerializer, ApartmentSerializer, WaterMeterSerializer, AIAnomalySerializer
from decimal import Decimal # Добавь эту строку в самый верх

class DistrictViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = District.objects.all()
    serializer_class = DistrictSerializer

class ApartmentViewSet(viewsets.ModelViewSet):
    queryset = Apartment.objects.all()
    serializer_class = ApartmentSerializer

class ApartmentViewSet(viewsets.ModelViewSet):
    queryset = Apartment.objects.all()
    serializer_class = ApartmentSerializer

    # 1. Логин по номеру телефона
    @action(detail=False, methods=['post'])
    def login_by_phone(self, request):
        phone = request.data.get('phone')
        try:
            # Ищем квартиру по номеру телефона
            apartment = Apartment.objects.get(phone_number=phone)
            serializer = self.get_serializer(apartment)
            return Response(serializer.data)
        except Apartment.DoesNotExist:
            return Response({'error': 'Пользователь не найден'}, status=404)

    # 2. Регистрация (создание новой квартиры/клиента)
    @action(detail=False, methods=['post'])
    def register_client(self, request):
        data = request.data
        try:
            # Создаем новую запись
            apartment = Apartment.objects.create(
                district_id=data.get('district_id'),
                address=data.get('address'),
                owner_name=data.get('owner_name'),
                phone_number=data.get('phone'),
                has_debt=False
            )
            # Сразу создаем ему пустой счетчик
            WaterMeter.objects.create(
                apartment=apartment,
                serial_number=f"SN-{random.randint(10000, 99999)}",
                current_reading=0.0
            )
            serializer = self.get_serializer(apartment)
            return Response(serializer.data, status=201)
        except Exception as e:
            return Response({'error': str(e)}, status=400)

    # ... (твои старые функции report_leak и ping_meter остаются ниже) ...
    # === НОВАЯ ФУНКЦИЯ 1: Клиент сообщает об утечке ===
    # Будет доступна по адресу: POST /api/apartments/{id}/report_leak/
    @action(detail=True, methods=['post'])
    def report_leak(self, request, pk=None):
        apartment = self.get_object()
        
        # Проверяем, есть ли у квартиры счетчик
        try:
            meter = apartment.meter
        except WaterMeter.DoesNotExist:
            return Response({'error': 'Счетчик не найден'}, status=status.HTTP_400_BAD_REQUEST)

        # Создаем новую аномалию в базе
        anomaly = AIAnomaly.objects.create(
            meter=meter,
            risk_level='critical', # Ставим критичный уровень
            description=f"СРОЧНАЯ ЗАЯВКА ОТ ЖИТЕЛЯ. Адрес: {apartment.address}. Владелец: {apartment.owner_name}."
        )
        
        return Response({'status': 'Заявка принята! Бригада выезжает.'}, status=status.HTTP_201_CREATED)

    # === НОВАЯ ФУНКЦИЯ 2: Симуляция запроса свежих данных ===
    # Доступна по: POST /api/apartments/{id}/ping_meter/
    @action(detail=True, methods=['post'])
    def ping_meter(self, request, pk=None):
        apartment = self.get_object()
        try:
            meter = apartment.meter
        except WaterMeter.DoesNotExist:
            return Response({'error': 'Счетчик не найден'}, status=status.HTTP_400_BAD_REQUEST)

        # Генерируем число и ПРИВОДИМ его к типу Decimal
        added_volume = Decimal(str(round(random.uniform(0.1, 0.5), 2)))
        
        meter.current_reading += added_volume
        meter.is_online = True 
        meter.save()

        return Response({
            'serial_number': meter.serial_number,
            'current_reading': str(meter.current_reading),
            'is_online': meter.is_online
        })

# Остальные ViewSet-ы остаются без изменений
class WaterMeterViewSet(viewsets.ModelViewSet):
    queryset = WaterMeter.objects.all()
    serializer_class = WaterMeterSerializer

class AIAnomalyViewSet(viewsets.ModelViewSet):
    queryset = AIAnomaly.objects.all()
    serializer_class = AIAnomalySerializer