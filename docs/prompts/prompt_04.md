# Промпт 04

## Параметры

| Параметр | Значение |
| ----- | ----- |
| **Agent** | Cursor IDE |
| **Plugins, rules, skills, MCPs** | rule: log-agent-prompts |
| **Context** | @docs/angular-editor_MEMORY_BANK.md, projects/angular-editor |
| **Mode** | agent |
| **Model** | auto |

## Текст промпта

```
Поищи в projects/angular-editor логические баги: contenteditable, синхронизация с формами,
blur/focus, переключение HTML/visual, несколько редакторов на странице.
Оформи таблицей — файл:строка, в чём баг, насколько критично.
```

## Результат

```
Найдены проблемы с customClasses без проверки, null parent при blur, selection в exec(),
коллизии id toolbar; занесено в раздел про баги отчёта.
```
