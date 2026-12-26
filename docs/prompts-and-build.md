**Русский** | [English](en/prompts-and-build.md)

# Промпты китов и сборка

## Кастомные Markdown-промпты (`kits/<kit>/prompts/*.md`)

Любой кит может содержать инструкции в формате `.md` внутри `kits/<kit>/prompts/` (например, `kits/deep-research/prompts/mcp-research.md`).

При запуске песочницы они устанавливаются нативно:
- **Antigravity (`agy`):** `~/.gemini/config/plugins/<kit>/` (`plugin.json` + `rules/AGENTS.md` для `always_on`; для `type: skill` — `skills/<name>/SKILL.md`).
- **OpenCode:** `~/.config/opencode/rules/<name>.md` (путь регистрируется в `instructions` внутри `opencode.json`; для `type: skill` — `skills/<name>/SKILL.md`).

После изменения любого `.md` в `kits/<kit>/prompts/` синхронизируйте `spec.yaml`:

```bash
python3 ./ci/sync_prompts.py
python3 ./ci/sync_prompts.py --check   # Проверка без изменений (используется в CI)
```

## Локальная сборка

```bash
# Собрать базовый и :media образы
./ci/build.sh

# Или напрямую
docker build -t antigravity-sbx-patched:latest -f ci/Dockerfile .
docker build -t antigravity-sbx-patched:media -f kits/media-operator/Dockerfile kits/media-operator
```

Сборка использует upstream `docker.io/sbx/antigravity:latest`, при необходимости устанавливает `python3`, применяет `antigravity-hakimi`, проверяет статус (`patched`), блокирует бинарник (`chmod 0555`) и отключает автообновление (`AGY_CLI_DISABLE_AUTO_UPDATE=true`).

## Автоматическая сборка (GitHub Actions)

Workflow `.github/workflows/build-and-publish.yml`:
- запускается на push в `main`, теги `v*`, вручную (`workflow_dispatch`) и ежедневно по расписанию;
- проверяет синхронизацию промптов (`sync_prompts.py --check`);
- валидирует все `kits/*/spec.yaml` и синтаксис `install`/`startup` хуков (`ci/validate_kits.py`);
- проверяет обновление upstream-образа и `antigravity-hakimi`;
- собирает и публикует базовый образ, `:media`, workload-киты (`antigravity`, `antigravity-local`) и все mixin-киты в GHCR (при ошибке любого кита сборка падает);
- удаляет устаревшие безымянные версии через `ci/prune_ghcr.py`.
