import os
from django.conf import settings

import cv2
import numpy as np
import random
import pandas as pd
from decimal import Decimal
from ultralytics import YOLO
from sklearn.ensemble import IsolationForest

from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status

from .models import District, Apartment, WaterMeter, AIAnomaly
from .serializers import DistrictSerializer, ApartmentSerializer, WaterMeterSerializer, AIAnomalySerializer

# === АРСЕНАЛ НЕЙРОСЕТЕЙ (Реестр моделей) ===
# === АРСЕНАЛ НЕЙРОСЕТЕЙ (Абсолютные пути) ===
print("⏳ Загрузка Computer Vision ИИ в память...")

# settings.BASE_DIR автоматически находит папку Vodkanal, где лежит manage.py
AI_MODELS = {
    # 'ultra_2': YOLO(os.path.join(settings.BASE_DIR, 'ultra_2.pt')),
    # 'ultra_3': YOLO(os.path.join(settings.BASE_DIR, 'ultra_3.pt')),
    # 'ultra_model': YOLO(os.path.join(settings.BASE_DIR, 'ultra_model.pt')),
    # 'meter_1': YOLO(os.path.join(settings.BASE_DIR, 'meter_model.pt')),
    # 'meter_2': YOLO(os.path.join(settings.BASE_DIR, 'meter_model_2.pt')),
    
    # Оставляем только ту, которая 100% лежит в папке:
    'best': YOLO(os.path.join(settings.BASE_DIR, 'best.pt')),
}
DEFAULT_MODEL = 'best'
print("✅ CV-модели успешно загружены!")

# --- БАЗОВЫЕ КЛАССЫ ДЛЯ АДМИНКИ ---
class DistrictViewSet(viewsets.ModelViewSet):
    queryset = District.objects.all()
    serializer_class = DistrictSerializer

class WaterMeterViewSet(viewsets.ModelViewSet):
    queryset = WaterMeter.objects.all()
    serializer_class = WaterMeterSerializer

class AIAnomalyViewSet(viewsets.ModelViewSet):
    queryset = AIAnomaly.objects.all()
    serializer_class = AIAnomalySerializer

# --- ГЛАВНЫЙ КЛАСС КВАРТИР И ЛОГИКА ---
class ApartmentViewSet(viewsets.ModelViewSet):
    queryset = Apartment.objects.all()
    serializer_class = ApartmentSerializer

    # ML-Функция поиска утечек (Из FastAPI)
    def detect_leak(self, history_diffs, current_diff):
        if len(history_diffs) < 5:
            return False, "Недостаточно данных для ИИ-анализа"
            
        df = pd.DataFrame(history_diffs + [current_diff], columns=["consumption"])
        # Изолирующий лес ищет аномалии в потреблении
        model = IsolationForest(contamination=0.1, random_state=42)
        model.fit(df[["consumption"]])
        
        # Проверяем текущий расход
        pred = model.predict(pd.DataFrame([[current_diff]], columns=["consumption"]))
        is_anomaly = bool(pred[0] == -1)
        
        if is_anomaly:
            return True, "⚠️ ИИ обнаружил аномальный расход (возможна утечка)!"
        return False, "Расход в пределах нормы."


    @action(detail=False, methods=['post'])
    def login_by_phone(self, request):
        phone = request.data.get('phone')
        try:
            apartment = Apartment.objects.get(phone_number=phone)
            serializer = self.get_serializer(apartment)
            return Response(serializer.data)
        except Apartment.DoesNotExist:
            return Response({'error': 'Пользователь не найден'}, status=404)

    @action(detail=True, methods=['post'])
    def ping_meter(self, request, pk=None):
        apartment = self.get_object()
        try:
            meter = apartment.meter
            added_volume = Decimal(str(round(random.uniform(0.1, 0.5), 2)))
            meter.current_reading += added_volume
            meter.is_online = True 
            meter.save()
            return Response({
                'serial_number': meter.serial_number,
                'current_reading': str(meter.current_reading),
                'is_online': meter.is_online
            })
        except Exception:
            return Response({'error': 'Ошибка счетчика'}, status=400)

    @action(detail=True, methods=['post'])
    def report_leak(self, request, pk=None):
        apartment = self.get_object()
        meter = apartment.meter
        AIAnomaly.objects.create(
            meter=meter,
            risk_level='critical',
            description=f"СРОЧНАЯ ЗАЯВКА ОТ ЖИТЕЛЯ: {apartment.address}"
        )
        return Response({'status': 'Заявка принята!'})

    # 4. МУЛЬТИ-ИИ РАСПОЗНАВАНИЕ + АНАЛИЗ УТЕЧЕК
    @action(detail=True, methods=['post'])
    def upload_meter_image(self, request, pk=None):
        apartment = self.get_object()
        
        if 'image' not in request.FILES:
            return Response({'error': 'Нет изображения'}, status=status.HTTP_400_BAD_REQUEST)

        image_file = request.FILES['image']
        requested_model = request.data.get('model_version', DEFAULT_MODEL)
        
        if requested_model in AI_MODELS:
            active_model = AI_MODELS[requested_model]
        else:
            active_model = AI_MODELS[DEFAULT_MODEL]
            requested_model = DEFAULT_MODEL + " (fallback)"

        try:
            file_bytes = np.asarray(bytearray(image_file.read()), dtype=np.uint8)
            img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

            results = active_model(img)
            boxes = results[0].boxes

            if len(boxes) == 0:
                return Response({'error': f'Модель {requested_model} ничего не нашла на фото'}, status=200)

            names = active_model.names 
            main_border = None
            digits = []

            for box in boxes:
                conf = box.conf[0].item()
                if conf < 0.4: 
                    continue
                    
                cls_id = int(box.cls[0].item())
                class_name = names[cls_id]
                
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                x_center = (x1 + x2) / 2
                y_center = (y1 + y2) / 2

                if class_name == 'border_water_meter_number':
                    if main_border is None or conf > main_border['conf']:
                        main_border = {'x1': x1, 'y1': y1, 'x2': x2, 'y2': y2, 'conf': conf}
                elif class_name.isdigit(): 
                    digits.append({'x_center': x_center, 'y_center': y_center, 'char': class_name})
                elif class_name == 'border_decimal_point':
                    digits.append({'x_center': x_center, 'y_center': y_center, 'char': '.'})

            if not digits:
                 return Response({'error': f'Цифры не найдены моделью {requested_model}'}, status=200)

            valid_digits = []

            if main_border:
                box_width = main_border['x2'] - main_border['x1']
                box_height = main_border['y2'] - main_border['y1']
                pad_x, pad_y = box_width * 0.08, box_height * 0.08
                
                safe_x1, safe_x2 = main_border['x1'] - pad_x, main_border['x2'] + pad_x
                safe_y1, safe_y2 = main_border['y1'] - pad_y, main_border['y2'] + pad_y

                for d in digits:
                    if safe_x1 <= d['x_center'] <= safe_x2 and safe_y1 <= d['y_center'] <= safe_y2:
                        valid_digits.append(d)
            else:
                valid_digits = digits

            if not valid_digits:
                return Response({'error': 'Цифры не попали в безопасную рамку'}, status=200)

            for d in valid_digits:
                if d['char'] == '.':
                    d['sort_x'] = d['x_center'] - (box_width * 0.03 if main_border else 5)
                else:
                    d['sort_x'] = d['x_center']

            valid_digits.sort(key=lambda d: d['sort_x'])
            clean_numbers = "".join([d['char'] for d in valid_digits])

            if clean_numbers.count('.') > 1:
                parts = clean_numbers.split('.')
                clean_numbers = parts[0] + '.' + "".join(parts[1:])

            try:
                final_reading = Decimal(clean_numbers)
            except:
                return Response({'status': 'error', 'error': 'Ошибка формата', 'raw': clean_numbers}, status=200)

            # === МАГИЯ МАШИННОГО ОБУЧЕНИЯ (ML) ===
            meter = apartment.meter
            old_reading = meter.current_reading
            consumption = float(final_reading) - float(old_reading)
            
            is_anomaly = False
            ai_verdict = "Анализ не проводился"

            if consumption > 0:
                # Генерируем нормальную историю потребления для тестов (т.к. у нас пока нет таблицы истории)
                fake_history_diffs = [random.uniform(0.1, 0.5) for _ in range(10)]
                
                # Запускаем IsolationForest
                is_anomaly, ai_verdict = self.detect_leak(fake_history_diffs, consumption)

                if is_anomaly:
                    # Если найдена аномалия (расход слишком большой), ИИ сам создает тревогу в БД!
                    AIAnomaly.objects.create(
                        meter=meter,
                        risk_level='high',
                        description=f"ML IsolationForest: Обнаружен аномальный расход воды! Потреблено: {consumption:.2f} м³. Возможна пробоина трубы."
                    )

            # Обновляем БД
            meter.current_reading = final_reading
            meter.is_online = True
            meter.save()

            return Response({
                'status': 'success',
                'recognized_value': str(final_reading),
                'consumed_m3': f"{consumption:.2f}",
                'used_model': requested_model,
                'ai_analysis': ai_verdict,
                'message': f'Показания: {final_reading} м³. {ai_verdict}',
            })

        except Exception as e:
            return Response({'error': f'Внутренняя ошибка сервера: {str(e)}'}, status=500)