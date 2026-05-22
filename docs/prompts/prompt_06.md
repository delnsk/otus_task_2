# Промпт 06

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
Как тебе архитектура библиотеки — разделение компонент/toolbar/сервис, дубли кода,
насколько удобно расширять (custom buttons, классы)? Уместно ли для Angular 20+?
```

## Результат

```
Сервис перегружен, execCommand устарел, HttpClient не в модуле; плюсы — кастомизация toolbar.
Замечания в отчёте по архитектуре.
```
