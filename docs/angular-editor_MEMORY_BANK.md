# Memory Bank: @kolkov/angular-editor

> Заметки по репозиторию для ревью. Источники: `angular-editor/projects/angular-editor/`, README, package.json (ветка main, lib v3.0.5).

---

## Проектный обзор

| Параметр | Значение |
|----------|----------|
| **Название** | AngularEditor (`@kolkov/angular-editor`) |
| **Назначение** | Нативный WYSIWYG/Rich Text редактор для Angular |
| **Лицензия** | MIT |
| **Версия (lib)** | 3.0.5 |
| **Angular** | peer: ^20.0.0 \|\| ^21.0.0 |
| **Репозиторий** | https://github.com/kolkov/angular-editor |
| **Демо** | StackBlitz / angular-editor.kolkov.ru |

Библиотека оборачивает `contenteditable` + `document.execCommand`, даёт toolbar, загрузку изображений, переключение visual/HTML mode, интеграцию с Forms (`ngModel`, `formControlName`).

---

## Структура репозитория

```
angular-editor/
├── projects/
│   ├── angular-editor/          ← БИБЛИОТЕКА (scope review)
│   │   ├── src/lib/
│   │   │   ├── editor/          AngularEditorComponent
│   │   │   ├── ae-toolbar/      AeToolbarComponent
│   │   │   ├── ae-toolbar-set/  AeToolbarSetComponent
│   │   │   ├── ae-select/       AeSelectComponent (CVA)
│   │   │   ├── ae-button/       AeButtonComponent
│   │   │   ├── angular-editor.service.ts
│   │   │   ├── angular-editor.module.ts
│   │   │   ├── config.ts
│   │   │   └── utils.ts
│   │   ├── src/public-api.ts
│   │   ├── themes/default.scss
│   │   └── assets/icons/
│   └── angular-editor-app/      ← demo (вне scope, только примеры)
├── .github/workflows/           npm-publish.yml (тесты на tag)
├── README.md, CHANGELOG.md
└── package.json                 Angular CLI workspace
```

---

## Архитектура

### Публичный API (`public-api.ts`)

- `AngularEditorModule`
- `AngularEditorComponent`
- `AngularEditorService`, `UploadResponse`
- `AeToolbarComponent`, `AeButtonComponent`, `AeToolbarSetComponent`
- `AngularEditorConfig`, `CustomClass`

### Модуль

`AngularEditorModule` импортирует `CommonModule`, `FormsModule`, `ReactiveFormsModule`. **Не** импортирует `HttpClientModule` — потребитель обязан подключить сам (README).

### Компоненты

| Компонент | Роль |
|-----------|------|
| `AngularEditorComponent` | CVA, contenteditable, sanitize, paste, toggle mode |
| `AeToolbarComponent` | Кнопки, upload, link/video prompts |
| `AngularEditorService` | execCommand, selection, upload HTTP, custom classes, video embeds |

`AngularEditorService` — **provider на уровне компонента** (отдельный инстанс на каждый `<angular-editor>`).

### Конфигурация (`config.ts`)

`angularEditorConfig`: `sanitize: true`, `uploadUrl: 'v1/image'`, toolbar, fonts, customClasses (опционально).

---

## Ключевые потоки данных

1. **Ввод пользователя** → `(input)` → `onContentChange` → `innerHTML`/`innerText` → опционально `DomSanitizer.sanitize` → `onChange` (CVA).
2. **Внешнее значение** → `writeValue` → `refreshView` → `innerHTML` (с sanitize если `!== false`).
3. **Toolbar** → `execute` → `executeCommand` → `AngularEditorService.executeCommand` / `insertHtml` / `createLink`.
4. **Upload** → `onFileChanged` → `upload()` callback или `uploadImage()` POST или FileReader base64 → `insertImage`.
5. **HTML mode** → `toggleEditorMode` → `<pre><code contenteditable>` с id `sourceText{id}`.

---

## Безопасность и риски

| Область | Реализация | Риск |
|---------|------------|------|
| `sanitize: true` (default) | `DomSanitizer.sanitize(SecurityContext.HTML, …)` на выходе и при `writeValue` | Санитизация **после** вставки в DOM; `execCommand('insertHTML')` без предварительной очистки |
| `sanitize: false` | Сырой HTML в модель и `innerHTML` | XSS при отображении сохранённого HTML |
| `insertHtml`, `createLink`, video | Строковая сборка HTML + `execCommand` | Injection в атрибуты (`href`, `src`) |
| `rawPaste` | `insertHTML` с `text/plain` | Обход ожидания «только текст» |
| Upload | Только `file.type.includes('image/')` | Нет лимита размера; base64 в документ |
| HttpClient | Не в peerDependencies | Runtime error если забыли импорт |

---

## Тестирование и CI

- **Тесты:** Karma/Jasmine — `angular-editor.component.spec.ts` (2 теста), `angular-editor.service.spec.ts` (createCustomClass), мелкие spec у ae-button/ae-select.
- **Нет тестов:** sanitize, upload, XSS, toggleEditorMode, CVA edge cases.
- **CI:** `npm-publish.yml` — тесты только при push tag `v*`, не на каждый PR.

---

## Известные ограничения и TODO

- `document.execCommand` — deprecated API браузера.
- `// ToDo move to service` в `toggleEditorMode` (строка 348).
- Мёртвый код: `filterStyles`, `checkSelection` (не вызываются).
- `standalone: false` — модульная архитектура, не standalone-компоненты Angular 20+.
- Открытые issues на GitHub (67) — не анализировались в scope.

---

## Что смотрел в ревью

**Включено:** `projects/angular-editor/src/lib/**`, config, public-api, themes (косвенно), тесты lib, CI workflow.  
**Исключено:** demo-app детально, node_modules, полная история коммитов.
