# DeepSeek Provider for OpenCode

Mixin kit that enables OpenCode's built-in **DeepSeek** provider using `DEEPSEEK_API_KEY`
or an SBX host credential binding. It does not store the key in `opencode.json`; the
provider config references the environment variable instead.

```bash
sbx run opencode . \
  --kit ghcr.io/retr0xcc/deepseek-kit:latest \
  --env-file .env
```

Set the key in `.env` (or pass `-e`):

```dotenv
DEEPSEEK_API_KEY=...
# Optional: make DeepSeek the default model.
DEEPSEEK_MODEL=deepseek/deepseek-flash
```

OpenCode auto-enables the models.dev `deepseek` provider when the key is visible to
its background service. Verify after a few seconds:

```bash
opencode models | grep '^deepseek/'
opencode auth list | grep -i deepseek
```

The kit writes an explicit `providers.deepseek` entry (v2) or `provider.deepseek`
(v1) as a fallback for catalogs that do not ship the provider. The key itself is
never written to disk.

## Credential binding

The kit declares an optional `credential@1` for service `deepseek`. If you create
a host binding (interactive `sbx run`, or `~/.config/sbx/credentials.yaml`), SBX
injects `Authorization: Bearer ...` for `api.deepseek.com`. A stored binding takes
precedence over `DEEPSEEK_API_KEY` from `.env`; remove it with
`sbx secret rm deepseek -f` if you want the env-file key to be used instead.

## Network

The kit allows `api.deepseek.com:443` and `*.deepseek.com:443`. When combined with
the `crawl4ai-searxng` kit, that kit also allows general public Internet egress
while keeping LAN and cloud metadata blocked.

---

# Провайдер DeepSeek для OpenCode

Mixin-кит включает встроенный провайдер **DeepSeek** в OpenCode через
`DEEPSEEK_API_KEY` или host credential binding SBX. Ключ не записывается в
`opencode.json`; конфиг ссылается на переменную окружения.

```bash
sbx run opencode . \
  --kit ghcr.io/retr0xcc/deepseek-kit:latest \
  --env-file .env
```

Добавьте ключ в `.env` (или передайте через `-e`):

```dotenv
DEEPSEEK_API_KEY=...
# Опционально: сделать DeepSeek моделью по умолчанию.
DEEPSEEK_MODEL=deepseek/deepseek-flash
```

OpenCode сам включает провайдер `deepseek` из models.dev, когда ключ виден фоновому
сервису. Проверка через несколько секунд:

```bash
opencode models | grep '^deepseek/'
opencode auth list | grep -i deepseek
```

Кит также пишет явную запись `providers.deepseek` (v2) или `provider.deepseek`
(v1) на случай, если в каталоге нет провайдера. Сам ключ на диск не попадает.

## Credential binding

Кит объявляет опциональный `credential@1` для сервиса `deepseek`. Если создать
host binding (интерактивный `sbx run` или `~/.config/sbx/credentials.yaml`), SBX
инжектирует `Authorization: Bearer ...` для `api.deepseek.com`. Сохранённый binding
имеет приоритет над `DEEPSEEK_API_KEY` из `.env`; удалите его командой
`sbx secret rm deepseek -f`, если хотите использовать ключ из env-файла.

## Сеть

Кит разрешает `api.deepseek.com:443` и `*.deepseek.com:443`. В связке с китом
`crawl4ai-searxng` тот также разрешает общий публичный интернет, сохраняя блокировку
LAN и cloud metadata.
