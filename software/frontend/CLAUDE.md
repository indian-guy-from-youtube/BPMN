# Frontend + AI (для защиты — часть P2) — React 19, TypeScript, Vite, bpmn-js

Файлы `src/`: `App.tsx` (экраны: каталог, редактор, запуск, Inbox, статус, аналитика, AI-черновик), `BpmnEditor.tsx` + `RestrictedPaletteProvider.ts` (bpmn-js с ограниченной палитрой), `api.ts` (клиент `/api/v1`), `oidc.ts` (OIDC PKCE; `VITE_AUTH_MODE=demo` — Basic Auth). Конфиг через `VITE_*` (см. docker-compose).
Команды: `npm ci`, `npm run dev`, `npm run build` (tsc + vite), `npm run lint` (oxlint).

AI-часть лежит в backend: `software/backend/src/main/java/.../processplatform/ai/` (+ тесты `src/test/.../ai`, `resources/schemas/process-dsl.schema.json`, `documents/contracts/schemas`). Для защиты это P2; правки в любой части допустимы.
Контракт `documents/contracts/openapi.yaml` общий: клиентские типы в `api.ts` должны ему соответствовать; менять синхронно с backend.
Браузерные проверки: Playwright + Firefox.
