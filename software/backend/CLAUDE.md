# Backend (для защиты — часть P1) — Java 21, Spring Boot 3, Flowable 7, PostgreSQL

Пакет `kz.kaznu.diplom.processplatform` (`src/main/java/...`):
- `api/` — REST-контроллеры (process-definitions, instances, tasks, analytics), `api/dto`, `ApiExceptionHandler`.
- `service/` — логика поверх Flowable (определения, экземпляры, задачи, аналитика по history).
- `security/`, `config/SecurityConfiguration` — JWT resource server (Keycloak) + локальный Basic Auth (`LOCAL_AUTH_*`); обязательный claim `tenant_id`, все запросы tenant-scoped.
- `ai/` — для защиты часть P2 (DSL→BPMN, провайдер LLM); правки допустимы.
Ресурсы: `application.yml` (env: `DB_URL/DB_USERNAME/DB_PASSWORD`, `KEYCLOAK_*`, `AI_*`), `processes/` (авто-деплой), `keycloak/` (realm).

Тесты: `mvn test` (H2 e2e, Testcontainers PostgreSQL — нужен Docker, unit). `AiEvaluationTest` ходит в LLM, включается только через `scripts/ai-eval.sh`.
Контракт: `documents/contracts/openapi.yaml` — менять ответы API только вместе с ним синхронно с frontend.
Также у P1: `infra/` (Helm, k6), `Jenkinsfile`, корневые compose-файлы, `Dockerfile`.
