# AutoWater OS - Панель управления водоканалом

## Как запустить проект локально:

1. **База данных:** - Откройте pgAdmin и создайте пустую базу данных с названием `autowater_db`.
   - Проверьте логин и пароль в файле `config/settings.py` (блок DATABASES) и поменяйте на свои, если нужно.

2. **Установка библиотек:**
   В терминале выполните: `pip install -r requirements.txt`

3. **Настройка БД и генерация данных:**
   Выполните команды по очереди:
   - `python manage.py makemigrations`
   - `python manage.py migrate`
   - `python manage.py seed_db` (Сгенерирует районы, квартиры и тестовые данные)

4. **Запуск:**
   - Бэкенд: `python manage.py runserver 8080`
   - Фронтенд: Откройте `Index.html` через расширение Live Server в VS Code (или просто в браузере).