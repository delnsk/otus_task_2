# Промпт 05

## Параметры

| Параметр | Значение |
| ----- | ----- |
| **Agent** | Cursor IDE |
| **Plugins, rules, skills, MCPs** | rule: log-agent-prompts |
| **Context** | @docs/angular-editor_MEMORY_BANK.md |
| **Mode** | agent |
| **Model** | auto |

## Текст промпта

```
Отдельно пройдись по безопасности angular-editor: sanitize, innerHTML, вставка HTML и картинок,
upload. Объясни риски простым языком, укажи файл и строку.
```

## Результат

```
Риски XSS (sanitize:false, insertHtml, createLink), rawPaste, слабая проверка upload;
раздел безопасности в отчёте.
```
