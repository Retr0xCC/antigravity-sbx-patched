**Русский** | [English](en/network-and-secrets.md)

# Сеть и секреты

## Модель сетевой изоляции

В Docker Sandboxes действует приоритет запрета (**Deny-First Precedence**):

- **`antigravity` (Internet-Only):** `runtime.allow: ["*"]`, в `runtime.deny` — `localhost`, `host.docker.internal`, `*.local`, `*.internal`, `*.lan`, `*.home.arpa`, `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `127.0.0.0/8`, `169.254.0.0/16`, `::1`, `fc00::/7`, `fe80::/10`.
- **`antigravity-local` и `deep-research`:** открыт публичный интернет (`*`) и `host.docker.internal` (порты `:9222`, `:3000`, `:11235`, `:19988`); LAN (RFC 1918), `*.local`/`*.lan`/`*.home.arpa` и метаданные облака остаются заблокированы.

> Из-за семантики SBX «deny wins» нельзя одновременно разрешить `"*"` и ограничить `host.docker.internal` конкретными портами. Для строгой изоляции хостовых портов используйте MCP gateway или уберите `"*"` из политики.

## Настройка хостовой политики (`ci/init-network.sh`)

```bash
./ci/init-network.sh                        # Глобальная Internet-Only политика
./ci/init-network.sh --allow-host-services  # Разрешить host.docker.internal (для deep-research и /browser)
./ci/init-network.sh --sandbox my-sandbox   # Только для одной песочницы
./ci/init-network.sh --status               # Просмотр текущих правил
```

Если ранее применялся `ci/init-network.sh` без `--allow-host-services`, глобальный deny на `host.docker.internal` перекроет доступ к локальным MCP — перепримените с `--allow-host-services`.

## Секреты (`sbx secret` и `~/.config/sbx/credentials.yaml`)

Для передачи локальных HTTP-секретов (`browse`, `crawl4ai`) один раз разрешите plaintext HTTP на `localhost`:

```bash
sbx settings set secret.allowPlaintextHTTP localhost
```

Список сервисов `credential@1`, объявленных в китах:

| Сервис | Кит | Переменная | Домены инъекции |
| :--- | :--- | :--- | :--- |
| `google` | `antigravity`, `antigravity-local` | `GEMINI_API_KEY` | `generativelanguage.googleapis.com` (`x-goog-api-key`) |
| `crawl4ai` | `deep-research` | `CRAWL4AI_API_TOKEN` | `host.docker.internal:11235`, `localhost:11235` (`Bearer`) |
| `browse` | `deep-research` | `BROWSE_RELAY_TOKEN` | `host.docker.internal:19988`, `localhost:19988` (`Bearer`) |
| `deepseek` | `deepseek` | `DEEPSEEK_API_KEY` | `api.deepseek.com`, `*.deepseek.com` |
| `opencode-go` | `opencode-shared` | `OPENCODE_API_KEY` | `opencode.ai`, `*.opencode.ai` (`Bearer`) |

Важно:
- Сохранённый binding в `sbx secret` имеет приоритет над переменными из `.env`. Удалить binding: `sbx secret rm <service> -f`.
- Внутри песочницы для proxy-managed секретов видна заглушка `proxy-managed`, а реальное значение подставляется egress-прокси SBX.
- Если `google` не привязан, `agy` автоматически работает через OAuth (удобно в паре с `antigravity-shared-kit`).
- Не храните токены в workspace и коммитах — используйте `sbx secret` или gitignored `.env` с `--env-file`.
