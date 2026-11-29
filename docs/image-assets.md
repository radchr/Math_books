# База зображень (`assets/images/`)

Проєкт зберігає перевикористовувані растрові зображення (портрети вчених, об'єкти, ілюстрації) у `assets/images/` із контрольованим каталогом [`assets/images/manifest.json`](../assets/images/manifest.json), ліцензіями та SHA-256 контролем.

## Збережені асети

| ID | Файл | Призначення | Пресет / тон | Ліцензія |
|---|---|---|---|---|
| `basketball_ball` | `assets/images/basketball_ball.png` | **Баскетбольний м'яч за замовчуванням** для всіх нових відео | `sticker_clean` / `original` | CC BY-SA 3.0 (Wikimedia Commons) |
| `euler_portrait` | `assets/images/euler_portrait.png` | Портрет Леонарда Ейлера (1753, Handmann) | `portrait_circle` / `warm_mono` | Public Domain (Wikimedia Commons) |

## CLI-команди

Перегляд бази:
```bash
uv run math-books image list
uv run math-books image list --preset portrait_circle --json
```

Імпорт із локального файлу або URL (з детермінованою Pillow-обробкою):
```bash
uv run math-books image import \
  --url "https://..." \
  --id scientist_name \
  --title "Portrait title" \
  --author "Author / Source" \
  --license "Public Domain" \
  --preset portrait_circle \
  --tone warm_mono \
  --crop top \
  --tags "scientist,portrait"
```

### Пресети та тонування (`src/math_books/image_assets.py`)
- **`--preset`:**
  - `portrait_circle` — квадратний кроп (за замовчуванням `crop=top`, щоб не різати голову) + згладжена кругла альфа-маска.
  - `portrait_card` — вертикальна картка 4:5 із заокругленими кутами.
  - `book_cutout` — для чорно-білих малюнків/гравюр зі старих книг (білий папір → прозорість, темний штрих → світла крейда для темних сцен).
  - `sticker_clean` — збереження прозорості + акуратна обрізка зайвих полів.
  - `raw` — масштабування без обрізки/масок.
- **`--tone`:** `original`, `grayscale`, `warm_mono` (теплий архівний монохром під темний фон), `invert_chalk`.

## Використання в Manim-сценах

### 1. Баскетбольний м'яч за замовчуванням (`video_ui.py`)
Для всіх нових відео використовуйте реалістичний прозорий PNG `assets/images/basketball_ball.png` через хелпери у `src/math_books/video_ui.py`:
- `make_basketball_sprite(diameter=1.2, z_index=10.0)` — масштабує м'яч до потрібного розміру під конкретну сцену (більший на крупному плані, менший на діаграмі майданчика) і ставить `z_index=10.0`, щоб графіки/траєкторії завжди залишались **за** м'ячем.
- `spin_along_path(self, ball, arc, run_time=1.3, turns=1.1, direction="cw")` — рухає м'яч вздовж траєкторії з плавним обертанням за годинниковою (`direction="cw"`) або проти годинникової стрілки (`direction="ccw"`).

> **Важливо для Manim:** `ImageMobject` не є `VMobject`, тому групуйте спрайти через `Group(...)`, а не `VGroup(...)`. Для графіків і осей задавайте менший `z_index` (наприклад, `1`–`2`), щоб лінії не перекривали м'яч.

### 2. Декларативні блоки (`visual_blocks`)
- **`portrait_card`** (`src/math_books/visual_blocks/portrait_card.py`) — сцена представлення вченого: портрет у круглій/картковій рамці кольору теми (`frame: "circle" | "rounded" | "none"`, `border_role`), ім'я (`name_label`), роки/роль (`meta_label`), опційні `formula` та `quote_label`.
- **`image_stage`** (`src/math_books/visual_blocks/image_stage.py`) — демонстрація діаграм або PNG/SVG з опційною рамкою (`frame: "none" | "rounded" | "circle"`, `border_role`), формулою та підписом.

Обидва блоки автоматично включають байти зображення в render fingerprint (`video_builder.py`), тому оновлення асету гарантовано інвалідує `--skip-render`.
