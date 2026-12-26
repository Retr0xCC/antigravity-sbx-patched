**Русский** | [English](en/troubleshooting.md)

# Диагностика и частые проблемы

## Логи startup-хуков

```bash
sbx exec <sandbox> cat /var/log/sbx-kit-startup.log
# При необходимости от root:
sbx exec -u root <sandbox> cat /var/log/sbx-kit-startup.log
```

## Проверка MCP внутри песочницы

```bash
# OpenCode (после рестарта сервису нужно несколько секунд)
opencode mcp list
opencode debug config | jq '.mcp'

# Прямая проверка доступности сервисов хоста
curl -fsS http://127.0.0.1:9222/json/version
curl -fsS http://host.docker.internal:3000/health
curl -fsS http://host.docker.internal:11235/health
```

Если `opencode mcp list` сразу после старта пуст, подождите несколько секунд и повторите (или откройте `/mcps` в TUI).

## `browse` или `crawl4ai` возвращают HTTP `401`

1. Проверьте, что разрешён plaintext HTTP на `localhost`:
   ```bash
   sbx settings set secret.allowPlaintextHTTP localhost
   ```
2. Проверьте список секретов и привязок:
   ```bash
   sbx secret ls
   ```
   В `~/.config/sbx/credentials.yaml` должны быть binding для `crawl4ai` (`host.docker.internal:11235`, `localhost:11235`) и `browse` (`host.docker.internal:19988`, `localhost:19988`).
3. В startup-логе должно быть `proxy-managed by SBX credential binding`.

## Chromium CDP (`:9222`) для `/browser`

Запустите Chromium на хосте с remote debugging:

```bash
chromium --remote-debugging-port=9222 --user-data-dir="$HOME/.gemini/antigravity-browser-profile"
```

Переопределить порт внутри песочницы можно через `CHROMIUM_CDP_PORT` (или отключить значением `0`).

## Ошибка `uv: not found` или `PermissionError` на `/home/agent/.config`

Образы `sbx/antigravity:latest` (Debian 13 DHI) не содержат `uv` по умолчанию. Начиная с `rpi-edge-node-kit:1.1.1` и `math-labs-kit:1.1.1`:
- `uv` ставится в `/usr/local/bin` через `HOME=/root XDG_CONFIG_HOME=/root/.config UV_UNMANAGED_INSTALL=/usr/local/bin` (не трогает `/home/agent/.config`);
- для управляемого Python задаётся fallback `SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt` (только если переменная не задана).

Для старых песочниц можно исправить права без пересоздания:

```bash
sbx exec <sandbox> sudo chown -R agent:agent /home/agent/.config
```
