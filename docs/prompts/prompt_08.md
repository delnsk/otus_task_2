# Промпт 08

## Параметры

| Параметр | Значение |
| ----- | ----- |
| **Agent** | Cursor IDE |
| **Plugins, rules, skills, MCPs** | rule: log-agent-prompts |
| **Context** | @docs/angular-editor_MEMORY_BANK.md, spec-файлы, .github |
| **Mode** | agent |
| **Model** | auto |

## Текст промпта

```
Что с тестами и CI? Хватает ли покрытия для sanitize, upload, форм? README совпадает с API?
```

## Результат

```
Мало тестов у компонента, нет sanitize/upload; CI в основном при publish tag.
```
