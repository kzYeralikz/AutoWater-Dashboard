import random
from django.core.management.base import BaseCommand
from api.models import District, Apartment, WaterMeter, AIAnomaly

class Command(BaseCommand):
    help = 'Заполняет БД тестовыми данными водоканала Шымкента'

    def handle(self, *args, **kwargs):
        self.stdout.write('Удаление старых данных...')
        AIAnomaly.objects.all().delete()
        WaterMeter.objects.all().delete()
        Apartment.objects.all().delete()
        District.objects.all().delete()

        # 1. Создаем районы
        districts_data = ['Абайский', 'Аль-Фарабийский', 'Енбекшинский', 'Каратауский', 'Туранский']
        districts = {}
        for d_name in districts_data:
            districts[d_name] = District.objects.create(name=d_name)

        # 2. Создаем квартиры и счетчики
        streets = ['пр. Байдибек Би', 'ул. Курмангазы', 'мкр. Нурсат', 'мкр. Восток', 'ул. Толе би']
        first_names = ['Азамат', 'Ерали', 'Айгерим', 'Руслан', 'Динара', 'Илья', 'Мадина']
        last_names = ['Оспанов', 'Сыздыков', 'Ахметова', 'Ким', 'Иванов', 'Смагулова']

        meters_created = 0
        for i in range(1, 26):
            district = random.choice(list(districts.values()))
            address = f"{random.choice(streets)}, д. {random.randint(1, 150)}, кв. {random.randint(1, 99)}"
            owner = f"{random.choice(last_names)} {random.choice(first_names)[0]}."
            
            apartment = Apartment.objects.create(
                district=district, address=address, owner_name=owner, has_debt=random.choice([True, False, False])
            )

            WaterMeter.objects.create(
                apartment=apartment, serial_number=f"SHYM-{100000 + i}",
                is_online=random.choice([True, True, False]), current_reading=round(random.uniform(10.5, 500.0), 2)
            )
            meters_created += 1

        # 3. Генерируем аномалии
        all_meters = list(WaterMeter.objects.all())
        AIAnomaly.objects.create(meter=random.choice(all_meters), risk_level='critical', description="Непрерывный расход воды. Утечка.")
        AIAnomaly.objects.create(meter=random.choice(all_meters), risk_level='warning', description="Датчик зафиксировал магнит.")
        AIAnomaly.objects.create(meter=random.choice(all_meters), risk_level='info', description="Ожидается рост потребления на 15%.")

        self.stdout.write(self.style.SUCCESS('УРА! База успешно заполнена тестовыми данными! 🚀'))