# Карта потока: `sanitize` и вставка HTML в angular-editor

Репозиторий: [kolkov/angular-editor](https://github.com/kolkov/angular-editor)  
См. также: [angular-editor_MEMORY_BANK.md](./angular-editor_MEMORY_BANK.md)

---

## 1. Конфиг `AngularEditorConfig.sanitize`

| Свойство | Значение |
|----------|----------|
| **Тип** | `boolean?` |
| **По умолчанию** | `true` (`config.ts`, строка 90) |
| **Смысл** | Включить `DomSanitizer` при записи в модель и при `writeValue` |

**Несогласованная проверка в коде:**

- `onContentChange` (строки 224–225): `sanitize \|\| sanitize === undefined` → санитизация при `true` и `undefined`
- `refreshView` / `toggleEditorMode` (строки 279, 357, 366): `sanitize !== false` → то же поведение для `true`/`undefined`, но стиль проверки разный (риск расхождения при рефакторинге)

---

## 2. Места присвоения `innerHTML` / `insertHTML` / paste

| # | Файл:строка | Операция | Санитизация до DOM? |
|---|-------------|----------|---------------------|
| 1 | `angular-editor.component.ts:282` | `setProperty(..., 'innerHTML', sanitizedValue)` | Да (если `sanitize !== false`) |
| 2 | `angular-editor.component.ts:216` | Чтение `element.innerHTML` | N/A (чтение) |
| 3 | `angular-editor.component.ts:224-225` | `onChange(sanitizer.sanitize(...))` | Да на **выходе** в модель |
| 4 | `angular-editor.component.ts:326-360` | `toggleEditorMode` — innerHTML/innerText | Частично при возврате в visual |
| 5 | `angular-editor.component.ts:118` | `execCommand('insertHTML', false, text)` (rawPaste) | **Нет** |
| 6 | `angular-editor.service.ts:90` | `execCommand('insertHTML', false, html)` | **Нет** |
| 7 | `angular-editor.service.ts:175` | `execCommand('insertImage', ...)` | **Нет** (URL из upload/prompt) |
| 8 | `ae-toolbar` → `createLink`, video | → `insertHtml` | **Нет** |

---

## 3. Участие DomSanitizer

```typescript
// angular-editor.component.ts — импорт и DI
import {DomSanitizer} from '@angular/platform-browser';
// constructor: private sanitizer: DomSanitizer

// При изменении контента (строки 224-225)
this.onChange(this.config.sanitize || this.config.sanitize === undefined ?
  this.sanitizer.sanitize(SecurityContext.HTML, html) : html);

// При записи из формы (строки 279-282)
const sanitizedValue = this.config.sanitize !== false
  ? this.sanitizer.sanitize(SecurityContext.HTML, normalizedValue)
  : normalizedValue;
this.r.setProperty(this.textArea.nativeElement, 'innerHTML', sanitizedValue);
```

**Не используется:** `bypassSecurityTrustHtml`, сторонние санитайзеры (DOMPurify).  
**Ограничение Angular DomSanitizer:** очищает строку для **привязки**, но не защищает уже вставленный в `contenteditable` DOM от toolbar/`execCommand`.

---

## 4. Переключение visual ↔ HTML source mode

```mermaid
sequenceDiagram
  participant User
  participant Component as AngularEditorComponent
  participant DOM as contenteditable / pre/code

  User->>Component: toggleEditorMode(true) visual→source
  Component->>DOM: createText(innerHTML) → code#sourceText{id}
  Note over DOM: HTML показывается как text node, не экранированный source

  User->>Component: toggleEditorMode(false) source→visual
  Component->>DOM: sanitize(innerText) → innerHTML
  Component->>Component: onContentChange → sanitize → onChange
```

**Файлы:** `angular-editor.component.ts`, метод `toggleEditorMode`, строки 320–377.

**Риск:** в HTML-режиме пользователь редактирует «исходник» в `contenteditable` `<code>`; при возврате `innerText` → `innerHTML` может интерпретировать текст как разметку.

---

## 5. Upload изображений и `<img>`

```
onFileChanged (ae-toolbar.component.ts:327)
  ├─ config.upload(file) → watchUploadImage → insertImage(url)
  ├─ uploadUrl → editorService.uploadImage → insertImage(url)
  └─ FileReader.readAsDataURL → insertImage(dataUrl)
         └─ execCommand('insertImage', false, imageUrl)  // без sanitize
```

URL попадает в DOM напрямую; санитизация сработает только при следующем `onContentChange` на **строке модели**, не на live DOM.

---

## 6. Таблица файлов-источников

| Файл | Роль в потоке |
|------|----------------|
| `config.ts` | Default `sanitize: true` |
| `angular-editor.component.ts` | CVA, onContentChange, writeValue, refreshView, toggleEditorMode, onPaste |
| `angular-editor.service.ts` | insertHtml, createLink, insertImage, video HTML |
| `ae-toolbar.component.ts` | upload, insertUrl, insertVideo |
| `@angular/platform-browser` | DomSanitizer |

---

## 7. Примеры: `sanitize=true` vs `sanitize=false`

### sanitize=true (по умолчанию)

Пользователь вставляет через toolbar HTML `<img src=x onerror=alert(1)>`:

1. `insertHtml` → `execCommand('insertHTML')` — браузер может вставить элемент в DOM.
2. `onContentChange` → `sanitizer.sanitize(SecurityContext.HTML, html)` — опасные атрибуты **могут** быть удалены в строке модели.
3. Отображение в других местах приложения зависит от того, как consumer рендерит `htmlContent` (повторная санитизация нужна).

### sanitize=false

```typescript
editorConfig: AngularEditorConfig = { sanitize: false };
```

- `refreshView`: `innerHTML = normalizedValue` без очистки (строка 280–281).
- `onContentChange`: сырой `html` в `onChange` (строка 225, ветка false).
- Любой скриптовый HTML сохраняется в модели → **XSS** при `[innerHTML]="htmlContent"` в приложении.

---

## 8. Вывод по потоку

Санитизация **ориентирована на границу формы** (значение CVA), а не на **каждую мутацию DOM** внутри редактора. Пути `execCommand('insertHTML'|'insertImage')` и `sanitize: false` обходят защиту на уровне отображения внутри компонента.
