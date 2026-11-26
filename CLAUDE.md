# Diplom — low-code BPMN-платформа с AI-генерацией (КазНУ)

Общение на русском. Прототип, не production; честный статус — `documents/project/docs/implementation-status.md`. Не заявлять нереализованное.

## Единый рабочий процесс; разделение только для защиты
Проект ведётся как одно целое: любой агент правит любую часть, когда это нужно для работы системы. Два студента защищают каждый свою часть диплома (отчёты пишутся отдельно):
| Часть | Что защищает | Где код/документы |
|---|---|---|
| **P1 — backend/infra** | Flowable, API, безопасность, аналитика, деплой | `software/backend/**` (кроме `ai/`), `infra/`, `docker-compose*.yaml`, `Jenkinsfile`, `documents/participants/proger1` |
| **P2 — frontend/AI** | UI, BPMN-редактор, AI text→DSL→BPMN | `software/frontend/**`, `.../processplatform/ai/`, `resources/schemas`, `documents/contracts/schemas`, `ai-evaluation.md`, `documents/participants/proger2` |

Подробности по частям: `software/backend/CLAUDE.md`, `software/frontend/CLAUDE.md`.
**Общий контракт:** `documents/contracts/openapi.yaml` (REST `/api/v1/...`: process-definitions, instances, tasks, ai/process-drafts, analytics). Менять осознанно и синхронно; код frontend и backend должен совпадать с ним.

## Запуск
- Всё: `docker compose up -d --build` → UI http://localhost:5173, backend :8080, demo Basic Auth `student/student123`, tenant `demo`. Keycloak: профиль `keycloak` (:8081).
- Backend: `cd software/backend && mvn test` (нужен Docker для Testcontainers); frontend: `cd software/frontend && npm ci && npm run build && npm run lint`.
- AI: OpenAI-совместимый провайдер, env `AI_BASE_URL`, `AI_MODEL`, `AI_API_KEY` (по умолчанию Ollama :11434).

## Документы (читать по задаче)
`documents/project/docs/`: requirements/, architecture/, ai-evaluation.md, implementation-status.md. `documents/diagrams`, `documents/contracts/schemas/process-dsl.schema.json`.
Секреты не коммитить (`software/backend/.env` локальный). Push/удаление файлов — только с согласия пользователя.
