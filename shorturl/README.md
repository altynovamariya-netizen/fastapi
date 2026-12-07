# FastAPI: ToDo и сокращение ссылок

В проекте реализованы два микросервиса на FastAPI с сохранением данных в SQLite:

- `todo/` — управление списком задач (`GET /items`, `POST /items`, `GET /items/{item_id}`, `PUT /items/{item_id}`, `DELETE /items/{item_id}`)
- `shorturl/` — сокращение ссылок (`POST /shorten`, `GET /{short_id}`, `GET /stats/{short_id}`)

## Локальный запуск

Зависимости из `requirements.txt` устанавливаются в директории каждого сервиса (`todo` и `shorturl`), после чего сервер поднимается через `uvicorn`:

```bash
cd todo
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Сервис сокращения ссылок запускается аналогично из каталога `shorturl`.

## Запуск через Docker

### Именованные тома

Для сохранения баз SQLite при перезапуске контейнеров созданы тома `todo_data` и `shorturl_data`, примонтированные к `/app/data`:

```bash
docker volume create todo_data
docker volume create shorturl_data
```

### Сборка образов

Из корневой папки проекта собраны образы для обоих сервисов:

```bash
docker build -t altynova/todo-service:latest todo/
docker build -t altynova/shorturl-service:latest shorturl/
```

### Запуск контейнеров и образы в Docker Hub

Образы опубликованы в Docker Hub под именами `altynova/todo-service:latest` и `altynova/shorturl-service:latest`. Контейнеры запускаются с пробросом портов и подключением томов:

```bash
docker run -d -p 8001:8000 -v todo_data:/app/data --name todo altynova/todo-service:latest
docker run -d -p 8002:8000 -v shorturl_data:/app/data --name shorturl altynova/shorturl-service:latest
```

Эндпоинты и документация доступны по адресам:

- ToDo: `http://localhost:8001/docs`
- Short URL: `http://localhost:8002/docs`
