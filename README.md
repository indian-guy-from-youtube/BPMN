# BPMN Process Platform

Учебный проект платформы для моделирования и выполнения BPMN-процессов с AI-генерацией черновиков.

## Возможности прототипа

- Редактор BPMN 2.0 с ограниченной палитрой и импортом/экспортом диаграмм.
- Публикация процессов, запуск экземпляров и работа с назначенными задачами.
- Backend на Spring Boot и Flowable с tenant-scoped доступом.
- OIDC Authorization Code + PKCE через Keycloak.
- AI-конвейер «описание → проверенный DSL → черновик BPMN»; черновик не публикуется автоматически.
- Формы запуска и задач по полям, описанным в BPMN metadata.

Это прототип, а не готовая production-система. Детальный статус, ограничения и результаты проверок указаны в [implementation status](documents/project/docs/implementation-status.md).

## Структура

| Каталог | Содержание |
|---|---|
| `software/backend` | Java 21, Spring Boot, Flowable, PostgreSQL, OIDC/JWT и AI API |
| `software/frontend` | React, TypeScript, Vite, BPMN editor и PWA shell |
| `documents/contracts` | OpenAPI и JSON Schema для process DSL |
| `documents/project/docs` | Требования, архитектура, статус этапов и AI evaluation |
| `documents/diagrams` | Исходные диаграммы и Mermaid-описания |
| `documents/participants` | Разделение проектных задач между участниками |

## Быстрый запуск

Требуются JDK 21, Maven 3.9+, Node.js 20.19+, npm 10+ и Docker Compose. В корне backend задайте отдельный пароль для локальной PostgreSQL:

```sh
cd software/backend
export DB_PASSWORD='local-only-password'
docker compose up -d postgres
mvn spring-boot:run
```

Для frontend в другом терминале:

```sh
cd software/frontend
npm ci
npm run dev
```

Настройка локального Keycloak и подключение Ollama, в том числе запущенной на основном компьютере с GPU, описаны в [backend README](documents/backend/README.md). Для Ollama из VM задайте `AI_BASE_URL` на адрес, доступный по приватной сети; не публикуйте порт модели в интернет.

## Проверки

```sh
cd software/backend && mvn test
cd software/frontend && npm run build && npm run lint
```

PostgreSQL Testcontainers тест требует доступа к Docker. Все учебные сценарии BPMN и AI-сценарии синтетические и не являются подтверждёнными бизнес-процессами заказчика.

## Вклад в проект

Рабочие изменения вносятся в отдельную ветку от `main` и предлагаются через Pull Request. Не добавляйте `.env`, пароли, access tokens, `node_modules`, `dist` или Maven `target`.
