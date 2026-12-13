# Online Store API

REST API для управления интернет-магазином: товары, заказы, скидки и статистика.

## Стек

- Python
- FastAPI
- SQLite
- Pydantic
- Pytest
- Docker и Docker Compose

## Структура проекта

- `main.py` — API и эндпоинты FastAPI
- `test_main.py` — модульные тесты
- `requirements.txt` — зависимости проекта
- `Dockerfile` — сборка Docker-образа
- `docker-compose.yml` — запуск через Docker Compose
- `data/` — база данных SQLite

## Возможности API

Реализовано 10 REST API методов:

1. Создание товара
2. Получение списка товаров
3. Получение товара по ID
4. Обновление товара
5. Удаление товара
6. Создание заказа с расчётом стоимости
7. Получение списка заказов
8. Получение заказа по ID
9. Расчёт скидки на заказ
10. Получение статистики заказов

## Запуск через Docker (рекомендуемый способ)

```bash
docker compose up --build
```

Сервис будет доступен:

- API: http://localhost:8000
- Swagger: http://localhost:8000/docs

## Запуск локально

Установка зависимостей:

```bash
pip install -r requirements.txt
```

Запуск сервера:

```bash
uvicorn main:app --reload
```

## Запуск тестов

```bash
pytest -v
```