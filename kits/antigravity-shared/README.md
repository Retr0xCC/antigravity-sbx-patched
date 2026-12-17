# Antigravity Shared Auth & Settings Mixin (`antigravity-shared`)

`kind: mixin` для Docker Sandboxes (`sbx`), который переиспользует авторизацию Google (`agy login`), состояние онбординга и общие настройки (`settings.json`, `config.json`) между всеми вашими песочницами через `com.docker.sandbox/host-mount@1`.

## Что синхронизируется, а что остаётся изолированным

**Общее (лежит в host-mount `/home/agent/.antigravity-shared`):**
- `~/.config/antigravity/` (`credential-user-scope`) — прилинковано как директория
- `~/.gemini/antigravity-cli/antigravity-oauth-token-unified` и `antigravity-oauth-token-unified-session` — OAuth-сессия `agy`
- `~/.gemini/antigravity-cli/jetski_state.pbtxt`, `installation_id`, `cache/onboarding.json` и `cache/nux_state.json` — пройденный онбординг (выбор темы/политика конфиденциальности) и миграции
- `~/.gemini/antigravity-cli/settings.json` — `colorScheme`, `model`, `verbosity`, `editorMode`, `trustedWorkspaces` и т.д. *(ключ `modelProvider` автоматически исключается из общего файла и выставляется локально в каждой песочнице в зависимости от `GEMINI_API_KEY`)*
- `~/.gemini/config/config.json` — настройки плагинов

**Изолированное (уникально для каждой песочницы):**
- `conversations/`, `conversation_summaries.db`, `brain/`, `crashes/`, `log/`
- `~/.gemini/config/mcp_config.json` и `~/.gemini/config/plugins/` (у каждого кита свой набор MCP и правил)

## Использование

```bash
# Через локальный репозиторий (автоматически подключает antigravity-shared)
./ci/create-sandbox.sh --local --kit deep-research /path/to/project --start

# Отключить общий стейт для разовой чистой песочницы
./ci/create-sandbox.sh --local --no-shared /path/to/project

# Напрямую через sbx CLI
sbx run ./kits/antigravity-local /path/to/project --kit ./kits/antigravity-shared

# Или с явным каталогом на хосте
sbx create ./kits/antigravity-local /path/to/project \
  --kit ./kits/antigravity-shared \
  --mount "$HOME/.config/sbx-agy-shared:/home/agent/.antigravity-shared"
```

Внутри песочницы доступна команда `agy-shared-sync {status|push|pull}` (при старте также запускается фоновый синк `agy-shared-sync watch`, который подхватывает изменения после `agy login` или `/config`).
