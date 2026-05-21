# Контрольная работа №4 - ТРСП
Выполнила Тухватуллина Азалия, ЭФБО-02-24

Данный учебный проект демонстрирует различные возможности FastAPI, включая миграции базы данных, обработку ошибок, валидацию данных и тестирование.

## Возможности

- Миграции базы данных с помощью Alembic
- Пользовательская обработка исключений
- Валидация данных с использованием Pydantic
- Модульные тесты с pytest
- Асинхронные тесты с pytest-asyncio
- Генерация тестовых данных с помощью Faker

## Требования

- Python 3.8
- pip (менеджер пакетов Python)

## Установка

### 1. Клонирование репозитория

```bash
git clone <ссылка-на-ваш-репозиторий>
cd control_work_4
```

### 2. Создание и активация виртуального окружения

Linux/MacOS:
```bash
python -m venv venv
source venv/bin/activate
```

Windows:
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Установка зависимостей
```bash
pip install -r requirements.txt
```

### 4. Настройка переменных окружения
```bash
cp .env.example .env
```
По умолчанию используется SQLite, дополнительные настройки не требуются.

## Работа с миграциями базы данных

Первоначальная настройка Alembic
```bash
alembic init migrations
```

Создание начальной миграции
```bash
alembic revision --autogenerate -m "Начальная миграция с таблицей Product"
```

Применение начальной миграции
```bash
alembic upgrade head
```

После этого будет создана таблица products со следующими полями:
- id - первичный ключ
- title - название товара
- price - цена
- count - количество

Добавление тестовых данных
```bash
curl -X POST http://localhost:8000/products/ \
  -H "Content-Type: application/json" \
  -d '{"title":"Ноутбук","price":50000.00,"count":10}'

curl -X POST http://localhost:8000/products/ \
  -H "Content-Type: application/json" \
  -d '{"title":"Мышь","price":1500.00,"count":50}'
```

## Добавление поля description

Откройте файл app/models.py и убедитесь, что поле description добавлено в класс Product:
```python
class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    price = Column(Float)
    count = Column(Integer)
    description = Column(String, nullable=False, default="No description")
```

Создайте новую миграцию:
```bash
alembic revision --autogenerate -m "Добавление поля description в Product"
```

Примените вторую миграцию:
```bash
alembic upgrade head
```

## Проверка состояния миграций
```bash
alembic current
alembic history
```

## Запуск приложения

### Запуск сервера разработки

```bash
uvicorn app.main:app --reload
```

Приложение доступно по адресу: http://localhost:8000

## Документация API
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Эндпоинты

### Товары (Products)

| Метод | URL | Описание | Код ответа |
|-------|-----|----------|------------|
| POST | `/products/` | Создать товар | 201 |
| GET | `/products/{id}` | Получить товар | 200/404 |
| PUT | `/products/{id}` | Обновить описание | 200/404 |

### Обработка ошибок (Error Handling)

| Метод | URL | Описание | Код ответа |
|-------|-----|----------|------------|
| GET | `/trigger-exception-a` | Вызов CustomExceptionA | 400 |
| GET | `/trigger-exception-b` | Вызов CustomExceptionB | 404 |

### Обработка ошибок (Error Handling)

| Метод | URL | Описание | Код ответа |
|-------|-----|----------|------------|
| POST | `/users` | Создание нового пользователя | 201 / 422 |
| GET | `/users/{user_id}` | Получение пользователя по ID | 200/404 |
| DELETE | `/users/{user_id}` | Удаление пользователя | 204/404 |

##  Тестирование

### Запуск всех тестов
```bash
pytest
```

### Запуск с подробным выводом
```bash
pytest -v
```

### Запуск конкретного файла тестов
```bash
# Тесты обработки ошибок
pytest tests/test_error_handling.py -v

# Синхронные тесты пользователей
pytest tests/test_users.py -v

# Асинхронные тесты пользователей
pytest tests/test_users_async.py -v
```

### Запуск с оценкой покрытия кода
```bash
# Установите pytest-cov если ещё не установлен
pip install pytest-cov

# Запуск тестов с покрытием
pytest --cov=app tests/
```

## Примеры использования API

### 1. Работа с товарами
Создание товара:
```bash
curl -X POST http://localhost:8000/products/ \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Смартфон",
    "price": 25000.00,
    "count": 15
  }'
```

Получение товара:
```bash
curl http://localhost:8000/products/1
```

Обновление описания товара:
```bash
curl -X PUT http://localhost:8000/products/1 \
  -H "Content-Type: application/json" \
  -d '{"description": "Новый смартфон с отличной камерой"}'
```

### 2. Демонстрация обработки ошибок

Вызов исключения типа A:
```bash
curl http://localhost:8000/trigger-exception-a
```

Ответ:
```bash
{
  "status_code": 400,
  "message": "This is a custom exception A triggered",
  "error_type": "CustomExceptionA"
}
```

Вызов исключения типа B:
```bash
curl http://localhost:8000/trigger-exception-b
```

Ответ:
```bash
{
  "status_code": 404,
  "message": "Resource not found with custom exception B",
  "error_type": "CustomExceptionB"
}
```

### 3. Работа с пользователями и валидация
Создание пользователя (валидные данные):
```bash
curl -X POST http://localhost:8000/users \
  -H "Content-Type: application/json" \
  -d '{
    "username": "ivan_ivanov",
    "age": 25,
    "email": "ivan@example.com",
    "password": "securepass123",
    "phone": "+79001234567"
  }'
```

Ответ (201 Created):
```bash
{
  "username": "ivan_ivanov",
  "age": 25,
  "email": "ivan@example.com",
  "phone": "+79001234567"
}
```

Создание пользователя (невалидные данные)
```bash
curl -X POST http://localhost:8000/users \
  -H "Content-Type: application/json" \
  -d '{
    "username": "ivan_ivanov",
    "age": 15,
    "email": "invalid-email",
    "password": "short"
  }'
```

Ответ (422 Unprocessable Entity):
```bash
{
  "status_code": 422,
  "message": "Validation error: ...",
  "error_type": "ValidationError"
}
```

Получение пользователя:
```bash
curl http://localhost:8000/users/1
```

Удаление пользователя:
```bash
curl -X DELETE http://localhost:8000/users/1
```