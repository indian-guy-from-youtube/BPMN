# BPMN Process Platform

Учебный проект (дипломная работа, КазНУ): low-code платформа для моделирования и выполнения BPMN-процессов с AI-генерацией черновиков. Это прототип, а не production-система.

## Возможности

- Редактор BPMN 2.0 с ограниченной палитрой, шаблонами процессов, импортом файлов Camunda/Bizagi и экспортом в BPMN, SVG, PNG и PDF.
- Конструктор форм, сроки задач (SLA), групповые задачи (взять себе / вернуть в общий список).
- Публикация и версии процессов, запуск экземпляров, схема экземпляра с пройденным путём.
- Аналитика по процессам и просрочкам, журнал действий, уведомления.
- Backend на Spring Boot и Flowable с изоляцией по tenant; вход через Keycloak (OIDC + PKCE).
- AI-конвейер «описание → проверенный DSL → черновик BPMN» и доработка схемы диалогом. Черновик никогда не публикуется автоматически.
- Интерфейс на русском, казахском и английском.
- Мониторинг: Prometheus и Grafana.

## Структура

| Каталог | Содержание |
|---|---|
| `software/backend` | Java 21, Spring Boot, Flowable, PostgreSQL, OIDC/JWT и AI API |
| `software/frontend` | React, TypeScript, Vite, редактор BPMN |
| `documents/contracts` | OpenAPI и JSON Schema для process DSL |
| `documents` | Требования, архитектура, диаграммы, оценка AI и отчёты участников |
| `infra` | Prometheus/Grafana, Helm chart, k6 smoke test |

## Быстрый запуск

### 1. Что нужно установить

- Docker Desktop (или Docker Engine) с Docker Compose **2.24 или новее**. Java, Maven и Node.js не нужны: всё собирается внутри Docker.
- git.
- Для Docker выделите не меньше 6 ГБ памяти: стек поднимает 6 контейнеров.

### 2. Склонировать репозиторий

```bash
git clone https://github.com/FammeLn/BPMN.git
cd BPMN
```

### 3. Ключи для AI (по желанию)

Без ключей работает всё, кроме AI-генерации и AI-доработки схем.

```bash
cp software/backend/.env.example software/backend/.env
```

Впишите в `software/backend/.env` хотя бы `GROQ_API_KEY`. Остальные ключи станут запасными провайдерами, если основной не ответит. Бесплатные ключи:

| Переменная | Где получить |
|---|---|
| `GROQ_API_KEY` | https://console.groq.com/keys |
| `GEMINI_API_KEY` | https://aistudio.google.com/apikey |
| `OPENROUTER_API_KEY` | https://openrouter.ai/settings/keys |

Основной провайдер задаётся `AI_PROVIDER` (по умолчанию `groq`). Остальные настройки описаны в комментариях `.env.example`. Файл `.env` не коммитится.

### 4. Запуск

```bash
docker compose up -d --build
```

Первая сборка занимает 5–10 минут, после неё ещё около минуты стартует Keycloak. Состояние сервисов: `docker compose ps`. Остановка: `docker compose down` (данные сохраняются в томах Docker).

### 5. Адреса и логины

| Что | Адрес | Логин |
|---|---|---|
| Приложение | http://localhost:5173 | кнопка «Войти через Keycloak»: `student` / `student123` (полные права, tenant `demo`) или `viewer` / `viewer123` (только чтение) |
| Keycloak (админка) | http://localhost:8081/admin | `admin` / `admin123` |
| Grafana | http://localhost:3000 | `admin` / `admin123` |
| Prometheus | http://localhost:9090 | — |
| Backend API | http://localhost:8080 | — |

Все учётные данные демонстрационные, только для локальной машины. Пароли переопределяются переменными окружения (`KEYCLOAK_ADMIN_PASSWORD`, `GRAFANA_ADMIN_PASSWORD`).

### Частые проблемы

- **Заняты порты** 5173, 8080, 8081, 3000, 9090 или 5432: остановите то, что их занимает. Порты Keycloak, Grafana и Prometheus можно сменить переменными `KEYCLOAK_PORT`, `GRAFANA_PORT`, `PROMETHEUS_PORT`.
- **Ошибка Compose про `env_file` / `required`:** обновите Docker Compose до 2.24 или новее.
- **Вход не проходит сразу после старта:** Keycloak ещё запускается, подождите минуту.
- **Открывайте именно `localhost`,** а не IP машины: иначе Keycloak не вернёт в приложение после входа.
- **Поменяли `.env`:** перезапустите backend командой `docker compose up -d backend`.
- **AI отвечает ошибкой провайдера:** проверьте ключ в `.env` и лимиты бесплатного тарифа; при нескольких ключах используется следующий провайдер.

### Запасной режим без Keycloak

Вход по Basic Auth без окна логина (только для локальной отладки):

```bash
docker compose -f docker-compose.yaml -f docker-compose.local-auth.yaml up -d --build
```

Параметры: `LOCAL_AUTH_USERNAME`, `LOCAL_AUTH_PASSWORD`, `LOCAL_AUTH_TENANT`.

## Разработка без Docker

Нужны JDK 21, Maven 3.9+, Node.js 20.19+ и npm 10+.

```bash
cd software/backend && mvn test
```

```bash
cd software/frontend && npm ci && npm run build && npm run lint
```

Тесты backend с Testcontainers требуют доступа к Docker. Оценка AI на реальной модели запускается отдельно: `software/backend/scripts/ai-eval.sh`.

Все учебные процессы и AI-сценарии синтетические и не являются подтверждёнными бизнес-процессами заказчика.

## Вклад в проект

Изменения вносятся в отдельную ветку и предлагаются через Pull Request. Не добавляйте `.env`, пароли, access tokens, `node_modules`, `dist` или Maven `target`.
