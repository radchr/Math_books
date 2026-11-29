<div align="center">

# 📐 Math_books

### Автоматизована студія науково-популярних STEM-відео з верифікацією кожної формули, слова й кадру

**Від ідеї та математичної книги — до готових `9:16` Shorts і `16:9` YouTube-есе до 20 хвилин українською, англійською та російською.**

[![Python 3.13+](https://img.shields.io/badge/Python-3.13%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](pyproject.toml)
[![Manim](https://img.shields.io/badge/Manim-9%3A16%20Shorts-F59E0B?style=for-the-badge)](src/math_books/localized_lesson_scene.py)
[![Remotion 4](https://img.shields.io/badge/Remotion%204-16%3A9%20Long--Form-38BDF8?style=for-the-badge&logo=react&logoColor=white)](renderer-js/)
[![SymPy Gate](https://img.shields.io/badge/SymPy-Verified%20Math-34D399?style=for-the-badge)](src/math_books/sympy_checks.py)
[![Faster-Whisper](https://img.shields.io/badge/Faster--Whisper-ASR%20QA-A855F7?style=for-the-badge)](src/math_books/voiceover_qa.py)
[![Languages](https://img.shields.io/badge/Langs-UK%20%7C%20EN%20%7C%20RU-1E293B?style=for-the-badge)](docs/three-language-videos.md)

[Чому Math_books](#-чому-math_books) •
[Два рушії](#-два-продакшн-рушії) •
[Архітектура](#-як-працює-пайплайн) •
[Швидкий старт](#-швидкий-старт) •
[CLI-команди](#-повний-довідник-cli) •
[Документація](#-документація)

</div>

---

## ✨ Чому Math_books?

Більшість генераторів навчального відео зупиняються на «красивій картинці», ігноруючи помилки в математиці, обірвані наголоси, перекриття тексту та дрейф звуку. **Math_books** побудований як **інженерний продакшн-конвеєр із жорсткими гейтами якості**:

| 🛡️ Нуль наукового «слопу» | 🎙️ Студійний контроль голосу | 🎬 Кінематографічний рендер |
| :--- | :--- | :--- |
| Жоден ролик — **ні з голосом, ні `music_only`** — не пройде до рендеру без схваленого досьє, точних `SymPy`-доведень і явних меж моделі. | **Gemini TTS** (+ автоматичний український fallback `StyleTTS2 → Piper → Edge TTS`) і локальний **`faster-whisper`** перевіряють кожне число, заперечення й термін. | **Manim `9:16`** із програмним контролем меж/перетинів кадру та **Remotion `16:9` (`AksiomaCinema`)** із точністю A/V-синхронізації **≤ 0.5 кадру** на 20 хв. |

---

## 🚀 Два продакшн-рушії

Обирайте формат під платформу — обидва рушії працюють на єдиному Python-ядрі (`SymPy` + `TTS` + `ASR QA` + `SHA-256 provenance`):

| Характеристика | 📱 Вертикальні Shorts (`9:16`) | 🎥 Довгі YouTube-есе (`16:9`) |
| :--- | :--- | :--- |
| **Призначення** | TikTok / YouTube Shorts / Reels (`20–70 с`) | Багатороздільні антології та розбори (`1–20 хв`) |
| **Роздільність** | `1080×1920`, `30 fps` (драфт `540×960`) | `1920×1080`, `30 fps` (драфт `960×540`) |
| **Рендерер** | **Manim** (`visual_blocks` + `LaTeX`) | **Remotion 4** (React + TypeScript + SVG + KaTeX) |
| **Візуальний стиль** | `neutral_dark`, `science_lab`, `basketball_dark` | **`AksiomaCinema`** (обсидіановий dark-editorial + генеративна SVG-математика) або картковий `AnthologyVideo` |
| **Звук** | `voiceover` (TTS + ASR) або `music_only` (музика + титри) | `voiceover` + пословні субтитри + тиха фонова музика + `youtube_chapters.txt` |
| **Ітерація** | `--draft` + авто-контроль меж і перетинів | `--chapter <id> --draft`, кеш чанків `segments/` + живий браузерний `npm run studio` |
| **Специфікація** | `content/bank/` → `content/lessons/<topic>.json` | `content/longform/<id>.json` |

> 📚 **Бонус-модуль — Оцифрування книг (`math-books digitize`):** локальний пайплайн збірки чистого Markdown із вирізаними ілюстраціями на основі сканів/HTML (`mathedu.ru`) та JSON-розмітки **MinerU**.

---

## 🧠 Як працює пайплайн

```mermaid
flowchart LR
    A["📝 Сценарій<br/>content/bank · lessons · longform"] --> B["🔬 SymPy & Editorial Gate<br/>content_review.py"]
    B --> C["🎙️ TTS / Музична база<br/>Gemini · UK Chain · assets/music"]
    C --> D["🎧 Локальний ASR & Acoustic QA<br/>faster-whisper + таймкоди"]
    D --> E["🎬 Рендер відео<br/>Manim 9:16 або Remotion 16:9"]
    E --> F["📦 Mux + Provenance + QA<br/>FFmpeg · .build.json · preview_frames"]
```

### Ключові технологічні переваги

- **🧩 Декларативний банк сценаріїв і модульні блоки (`9:16`):** зберігайте ідеї в `content/bank/` із миттєвим SQLite-пошуком, промотуйте в тримовний урок (`math-books bank promote`) і збирайте сцени з готових блоків: `equation_morph` (`TransformMatchingTex`), `probability_area` (3b1b `SampleSpace`), `physics_split`, `portrait_card`, `image_stage`, `compare_bars`, `step_chain`, `packs/basketball/`.
- **🎨 Банки медіа-активів (`assets/images/` і `assets/music/`):** вбудований Pillow-препроцесинг портретів і спрайтів (`portrait_circle`, `book_cutout`, `invert_chalk`) та каталог фонових треків (`procedural`, `lyria`, `musicgen`, `ace_step`, імпорт CC0) із SHA-256 трекінгом ліцензій.
- **🎞️ Масштабування 16:9 до 20 хвилин без збоїв:** multi-beat розділи (по 15–30 с на біт), кумулятивна синхронізація кадрів без накопичення дрейфу, заблокований чанковий кеш `segments/` із автоматичним очищенням застарілих фрагментів і локалізацією всіх SVG-діаграм на `uk`/`ru`/`en`.
- **🔒 Криптографічний ланцюжок довіри (`provenance`):** незмінні аудіокліпи (`audio/clips/`), per-topic блокування, `.render.json` і `.build.json` із SHA-256 хешами всіх вхідних файлів. Жоден прапорець (`--force`, `--skip-render`) не здатен обійти наукове рев'ю.

---

## ⚡ Швидкий старт

**Системні вимоги:** Python `>= 3.13`, [`uv`](https://docs.astral.sh/uv/), `ffmpeg`/`ffprobe`, `pdflatex` (для Manim) та Node.js `>= 20` (для 16:9 Remotion).

```bash
# 1. Встановлення Python-залежностей
uv sync
cp .env.example .env
# Додайте GEMINI_API_KEY у .env (ніколи не комітьте .env!)

# 2. (Опційно) Налаштування 16:9 Remotion-рендерера
cd renderer-js && npm ci && npx tsc --noEmit && cd ..

# 3. Перевірка стану всіх тем (суворо read-only)
uv run math-books list
```

### Збірка першого 9:16 Shorts за 3 кроки

```bash
uv run math-books review perelman_echo_distance --lang uk       # 1. Перевірка SymPy-досьє
uv run math-books build perelman_echo_distance --lang uk --draft # 2. Швидкий драфт 540×960
uv run math-books build perelman_echo_distance --lang uk        # 3. Фінальний 1080×1920 MP4
```

### Збірка 16:9 YouTube-антології (`AksiomaCinema`)

```bash
uv run math-books longform review math_paradoxes_pilot          # 1. SymPy-рев'ю
uv run math-books longform tts math_paradoxes_pilot             # 2. Озвучка + ASR + таймкоди
uv run math-books longform build math_paradoxes_pilot --draft   # 3. Драфт 960×540 (або без --draft для 1080p)
```

---

## 🛠️ Повний довідник CLI

<details>
<summary><b>📱 9:16 Shorts: банк сценаріїв, рев'ю, озвучка, музика, зображення та білд</b></summary>

```bash
# Банк сценаріїв (content/bank/ -> content/lessons/)
uv run math-books bank list
uv run math-books bank search --domain physics --tag acoustics
uv run math-books bank show perelman_echo_distance
uv run math-books bank promote perelman_echo_distance

# Обов'язкове науково-педагогічне рев'ю
uv run math-books review hack_a_shaq_math --lang uk --init
uv run math-books review hack_a_shaq_math --lang uk
uv run math-books review all

# Озвучка (Gemini TTS + авто-fallback для uk) або примусовий uk-ланцюжок
uv run math-books tts hack_a_shaq_math --lang uk --trim-edges
uv run math-books tts hack_a_shaq_math --lang uk --provider uk --uk-profile tyshyn --trim-edges
uv run math-books verify-audio hack_a_shaq_math --lang uk

# Музична база (assets/music/) та банк зображень (assets/images/)
uv run math-books music list
uv run math-books music generate my_beat --backend procedural --style energetic --bpm 124 --duration 32
uv run math-books music import /path/to/track.mp3 --id upbeat_cc0 --license "CC0-1.0" --source "https://..."
uv run math-books image list

# Рендер, муксинг і повна верифікація з прев'ю-кадрами
uv run math-books build hack_a_shaq_math --lang uk --draft
uv run math-books build hack_a_shaq_math --lang uk
uv run math-books verify hack_a_shaq_math --lang uk --frames
```

</details>

<details>
<summary><b>🎥 16:9 Long-Form Anthologies (Remotion JS / AksiomaCinema)</b></summary>

```bash
# Каталог антологій і SymPy-рев'ю
uv run math-books longform list
uv run math-books longform review <id> --init
uv run math-books longform review <id>

# Озвучка розділів + локальна перевірка Whisper + експорт bundle.json і youtube_chapters.txt
uv run math-books longform tts <id>
uv run math-books longform verify-audio <id>
uv run math-books longform bundle <id>

# Швидка ітерація одного розділу, 540p драфт або повний 1080p білд (до 20 хв)
uv run math-books longform build <id> --chapter 01_zero_nine --draft
uv run math-books longform build <id> --draft
uv run math-books longform build <id> --concurrency 4

# Інтерактивний live-прев'ю у браузері
cd renderer-js && npm run studio
```

</details>

<details>
<summary><b>📚 Оцифрування книг (digitize) та CI-перевірки</b></summary>

```bash
# Збірка Markdown + вирізані ілюстрації з mathedu.ru HTML і MinerU JSON
uv run math-books digitize --pages 13-16
uv run math-books digitize --pages 14 --source-pages 13-16 --out-dir /tmp/page-14

# Повний набір перевірок якості (Python ruff/ty + TypeScript tsc + unittest/hypothesis)
just check      # ruff format/check + ty check + renderer-js tsc --noEmit
just check-js   # тільки TypeScript перевірка renderer-js
just test       # усі юніт-, регресійні та property-based тести
just ci         # повний CI локально
```

</details>

---

## 🗂️ Структура проєкту

```text
Math_books/
├── src/math_books/
│   ├── cli.py                       # Єдиний CLI `math-books`
│   ├── longform.py                  # 16:9 оркестратор (SymPy, zero-drift bundle, чанковий кеш)
│   ├── content_review.py            # Науково-педагогічний гейт і CHECK_REGISTRY
│   ├── sympy_checks.py              # Безпечні AST-перевірені SymPy-чекери
│   ├── content_bank.py              # Банк сценаріїв + SQLite-індекс пошуку
│   ├── lessons.py                   # Декларативні тримовні уроки (voiceover / music_only)
│   ├── localized_lesson_scene.py    # Універсальний 9:16 Manim-рендерер із контролем перетинів
│   ├── visual_blocks/               # Модульні 9:16 блоки, теми, ui_strings.json
│   ├── tts_engine.py                # Gemini TTS + uk-fallback (StyleTTS2 -> Piper -> Edge)
│   ├── voiceover_qa.py              # Локальна ASR-перевірка (faster-whisper) та acoustic QA
│   ├── music_tracks.py              # Музична база (procedural / AI / import) + audio mixing
│   ├── image_assets.py              # Банк зображень із Pillow-пресетами та SHA-256 provenance
│   ├── video_builder.py             # Manim-рендер, WAV-конкатенація, ffmpeg mux, verify
│   └── build_sample_md.py           # Прототип оцифрування книг (mathedu + MinerU -> Markdown)
├── renderer-js/                     # Remotion 4 (AksiomaCinema.tsx, AnthologyVideo.tsx, MathVisuals.tsx)
├── content/
│   ├── bank/                        # Банк ідей і чернеток (*.json)
│   ├── lessons/                     # Декларативні тримовні 9:16 уроки (*.json)
│   └── longform/                    # Специфікації 16:9 відео-антологій (*.json)
├── content_reviews/                 # Версіоновані досьє наукового й педагогічного рев'ю
├── assets/                          # Перевикористовувані треки (music/), зображення (images/), схеми
├── tests/                           # unittest + hypothesis + layout-stress тести
└── .agents/skills/                  # AI-скіли для композиції, anti-slop аудиту та продакшну
```

---

## 📚 Документація

- 🎥 [Альтернативний 16:9 JS/Remotion-пайплайн (`AksiomaCinema`, до 20 хв)](docs/longform-js-pipeline.md)
- 🌍 [Тримовні декларативні 9:16 уроки (`uk` / `ru` / `en`)](docs/three-language-videos.md)
- 🖼️ [Банк зображень, спрайти та Pillow-пресети (`assets/images/`)](docs/image-assets.md)
- 🔬 [Процедура наукового та педагогічного рев'ю](docs/scenario-review.md)
- 📐 [Наукові припущення та перевірені приклади](docs/content-review.md)
- 🛡️ [Надійність пайплайну, provenance та статус артефактів](docs/review-hardening.md)
- 📦 [Архів ранніх тестових збірок (`test_videos/`)](test_videos/README.md)
