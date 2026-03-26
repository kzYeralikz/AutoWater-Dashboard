from ultralytics import YOLO

def main():
    print("🚀 Загружаем базовую модель YOLOv8 (nano)...")
    # ВСЕГДА начинаем с чистой базовой модели при таких проблемах!
    model = YOLO('best.pt') 

    print("🧠 Начинаем БРОНИРОВАННУЮ тренировку 24 000 фото на распознание рамок и тд...")
    
    # Твой путь к огромному датасету
    absolute_path = r"C:\Users\gabdu\Desktop\Vodkanal\WM_11\data.yaml"

    results = model.train(
        data=absolute_path, 
        epochs=150,           
        patience=30,          
        batch=24,             # Оставляем 16, чтобы не нагружать память
        imgsz=640,            
        device=0,             
        workers=2,            
        optimizer='AdamW',
        lr0=0.001,            # ЗАЩИТА 1: Маленький шаг обучения (чтобы не улететь в бесконечность)
        amp=False,            # ЗАЩИТА 2: Отключаем Mixed Precision. Это чуть замедлит обучение, но 100% спасет от NaN!
        cos_lr=True,          
        dropout=0.1,          
        plots=True,           
        name='TrainV1' # Новое имя для чистого старта
    )
    print("✅ Мега-обучение завершено без ошибок!")

if __name__ == '__main__':
    main()