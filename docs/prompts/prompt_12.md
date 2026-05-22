# Промпт 12

## Параметры

| Параметр | Значение |
| ----- | ----- |
| **Agent** | Cursor IDE |
| **Plugins, rules, skills, MCPs** | rule: log-agent-prompts |
| **Context** | @docs/result_template.md, @docs/source_task.md, все md по ревью |
| **Mode** | agent |
| **Model** | auto |

## Текст промпта

```
Собери итоговый отчёт code review в docs/angular-editor_review.md —
как в шаблоне @docs/result_template.md: описание проекта, проблемы по группам,
примеры кода (в т.ч. sanitize), рекомендации, вывод, список промптов в конце.
Каждое замечание с файлом и строкой.
```

## Результат

```
Готов docs/angular-editor_review.md для сдачи ДЗ, со ссылкой на sanitize_flow и приложением промптов.
```
