# Пакет ai/ — для защиты часть P2 (текст → DSL → BPMN)

Поток: `ProcessDraftController` (POST `/api/v1/ai/process-drafts`, scope `process:write`) → `ProcessDraftService.generate` (самокоррекция: до 3 исправлений, модели возвращаются черновик и ошибки) → `LlmClient` (цепочка OpenAI-compatible провайдеров с fallback и паузой по rate limit) → `ProcessDslValidator` (JSON Schema + семантика графа, опасные expressions) → `ProcessDslToBpmnTransformer` (DSL → BPMN 2.0 XML) → `ProcessDraftResponse` (черновик, без публикации). Промпт и few-shot примеры: `DraftPrompts`, `resources/ai/examples/`.
`FormMetadataParser` — разбор form metadata из BPMN для форм frontend. Ошибки: `AIProviderException`, `InvalidProcessDraftException` (обрабатывает `api/ApiExceptionHandler` P1).

- Конфиг: `process-platform.ai.*` в `application.yml` (`AiProperties`) ← env `AI_PROVIDER`, `<PROVIDER>_API_KEY/_MODEL`, `AI_FALLBACK_PROVIDERS`, `AI_MAX_CORRECTIONS`, переопределения `AI_BASE_URL/AI_MODEL/AI_API_KEY`. Подробно: `documents/backend/README.md`.
- Схема: `src/main/resources/schemas/process-dsl.schema.json` (второй экземпляр: `documents/contracts/schemas/` — отличается форматированием, менять содержимое синхронно).
- Тесты: `src/test/java/.../ai/` (`mvn test -Dtest='ProcessDsl*,FormMetadata*,BpmnToDsl*,DraftPrompts*,ProcessDraftService*'`, без Docker). Оценка на реальной LLM: `scripts/ai-eval.sh` (`AiEvaluationTest`, в обычном `mvn test` пропускается).
- Результаты оценки: `documents/project/docs/ai-evaluation.md` и каталоги `ai-evaluation/`. Не заявлять метрики, которых не измеряли.
