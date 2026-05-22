# Classroom Booking API

Простой сервис для бронирования учебных аудиторий на FastAPI.

## Запуск
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install fastapi uvicorn pydantic-settings
uvicorn app.main:app --reload
```
Swagger UI доступен по адресу: http://127.0.0.1:8000/docs

## Эндпоинты
* `GET /health` - проверка работы
* `GET /config` - настройки сервиса
* `GET /external-calendar/status` - асинхронный статус календаря
* `POST /rooms` - создать аудиторию
* `GET /rooms` - список аудиторий (пагинация и фильтры)
* `GET /rooms/{id}` - получить аудиторию
* `PATCH /rooms/{id}` - обновить аудиторию
* `DELETE /rooms/{id}` - удалить аудиторию (ошибка 409, если есть брони)
* `POST /bookings` - создать бронирование (заголовок X-Request-Id)
* `GET /bookings` - список бронирований (пагинация и фильтры)
* `GET /bookings/{id}` - получить бронирование
* `PATCH /bookings/{id}` - обновить бронирование (заголовок X-Request-Id)
* `DELETE /bookings/{id}` - удалить бронирование

## Важные особенности
* **Ограничение памяти:** все данные хранятся в оперативной памяти (in-memory). При перезапуске они удаляются.
* **Удаление аудиторий:** нельзя удалить аудиторию с активными бронями (будет возвращена ошибка 409).
* **Depends, settings, async:**
  * `Depends` используется для валидации X-Request-Id и пагинации.
  * `settings` берет настройки приложения из переменных среды с префиксом `COURSE_`.
  * `async` используется для имитации задержки внешнего календаря через `await asyncio.sleep`.

## Проверки в /docs
1. Выполнить `GET /health` (должен вернуть `{"status": "ok"}`).
2. Создать аудиторию через `POST /rooms`.
3. Создать бронь через `POST /bookings` (с указанием заголовка `X-Request-Id`).
4. Попробовать создать пересекающуюся бронь (ошибка 409).
5. Попробовать удалить аудиторию с активной бронью через `DELETE /rooms/{id}` (ошибка 409).
6. Удалить бронь через `DELETE /bookings/{id}`.
7. Удалить аудиторию через `DELETE /rooms/{id}` (успешно).
