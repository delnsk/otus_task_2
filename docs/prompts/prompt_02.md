# Промпт 02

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
По memory bank распиши структуру репозитория — какие папки за что отвечают.
Отдельно отметь, что включаем в code review, а что можно не разбирать (demo и т.п.).
```

## Результат

```
Описание дерева каталогов; в ревью — projects/angular-editor, CI; demo и node_modules вне scope.
```
