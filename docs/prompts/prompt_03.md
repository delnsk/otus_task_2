# Промпт 03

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
Где точка входа библиотеки? Проследи цепочку от импорта модуля до <angular-editor> в шаблоне.
Нужны конкретные файлы и строки.
```

## Результат

```
public-api → AngularEditorModule → AngularEditorComponent;
NG_VALUE_ACCESSOR, AngularEditorService, ngAfterViewInit/configure — с привязкой к строкам.
```
