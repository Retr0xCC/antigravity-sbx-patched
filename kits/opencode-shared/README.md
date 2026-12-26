# OpenCode Shared Config & Usage Limits Mixin (`opencode-shared`)

[English](#english) | [Русский](#русский)

---

<a name="english"></a>
## English

`kind: mixin` for Docker Sandboxes (`sbx`) that shares your OpenCode CLI UI/plugin configuration across sandboxes via `com.docker.sandbox/host-mount@1` and declares an optional proxy-managed **OpenCode Go** API key (`service: opencode-go`).

### Shared vs. Isolated
- **Shared (`/home/agent/.opencode-shared`):**
  - `~/.config/opencode/cli.json` (e.g. `@mynameistito/opencode-usage-limits`)
  - `~/.config/opencode/usage-limits.jsonc` (seeded on first run with DeepSeek sidebar/footer bar enabled)
- **Isolated per sandbox:**
  - `~/.config/opencode/opencode.json` / `opencode.jsonc` (per-kit MCP servers & rules)
  - `~/.local/share/opencode/opencode.db` (conversations)
  - `~/.config/opencode/service.json` and `~/.local/share/opencode/auth.json` (secrets stay in `sbx secret`)

### Usage
```bash
sbx run opencode . --kit ./kits/opencode-shared
# Or published:
sbx run opencode . --kit ghcr.io/retr0xcc/opencode-shared-kit:latest
```

To seed from your host config, copy `~/.config/opencode/cli.json` and `~/.config/opencode/usage-limits.jsonc` into the sandbox's shared mount directory (or run `opencode-shared-sync {status|pull|push|auto}` inside the sandbox).

### OpenCode Go API Key (`sk-...`)
Store your key safely on the host (never enters the sandbox):
```bash
sbx secret set opencode-go
```
Or configure it once via `sbx secret set-custom` for `opencode.ai` / `OPENCODE_API_KEY`. When bound, SBX injects `Authorization: Bearer <key>` on outbound requests to `opencode.ai`.

---

<a name="русский"></a>
## Русский

`kind: mixin` для Docker Sandboxes (`sbx`), который переиспользует конфигурацию плагинов и отображения баланса OpenCode CLI между песочницами через `com.docker.sandbox/host-mount@1` и объявляет опциональный proxy-managed ключ **OpenCode Go** (`service: opencode-go`).

### Что общее, а что изолировано
- **Общее (`/home/agent/.opencode-shared`):**
  - `~/.config/opencode/cli.json` (например, `@mynameistito/opencode-usage-limits`)
  - `~/.config/opencode/usage-limits.jsonc` (при первом запуске создаётся дефолт с баром DeepSeek в сайдбаре и футере)
- **Изолированное в каждой песочнице:**
  - `~/.config/opencode/opencode.json` / `opencode.jsonc` (MCP-серверы и правила конкретного кита)
  - `~/.local/share/opencode/opencode.db` (история сессий)
  - `~/.config/opencode/service.json` и `~/.local/share/opencode/auth.json` (ключи хранятся в `sbx secret`)

### Использование
```bash
sbx run opencode . --kit ./kits/opencode-shared
# Или из GHCR:
sbx run opencode . --kit ghcr.io/retr0xcc/opencode-shared-kit:latest
```

Чтобы забрать текущие настройки с хоста, скопируй `~/.config/opencode/cli.json` и `~/.config/opencode/usage-limits.jsonc` в каталог host-mount песочницы. Внутри песочницы доступна команда `opencode-shared-sync {status|pull|push|auto}`.

### Ключ OpenCode Go (`sk-...`)
Ключ безопасно хранится на хосте в `sbx secret` (внутрь контейнера попадает только заглушка `proxy-managed`):
```bash
sbx secret set opencode-go
```
При привязке прокси SBX автоматически подставляет `Authorization: Bearer <key>` на исходящие запросы к `opencode.ai` (включая `https://opencode.ai/inference/go/...`).
