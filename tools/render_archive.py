#!/usr/bin/env python3
"""Rebuild the public archive in index.html and its progressively enhanced data."""

import json
from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = ("Проекты", "Лекции", "Экскурсии", "Выставки")
SINGULAR = dict(zip(CATEGORIES, ("Проект", "Лекция", "Экскурсия", "Выставка")))
START = "<!-- ARCHIVE_START -->"
END = "<!-- ARCHIVE_END -->"


def material_count(value):
    if 11 <= value % 100 <= 14:
        word = "материалов"
    elif value % 10 == 1:
        word = "материал"
    elif 2 <= value % 10 <= 4:
        word = "материала"
    else:
        word = "материалов"
    return f"{value} {word}"


def card(work):
    category = work["category"]
    title = escape(work["title"])
    return f'''<li class="archive-item" data-category="{category}">
  <a class="work-card" data-work="{escape(work["id"])}" data-category="{category}" href="{escape(work["source"])}">
    <div class="work-cover"><img src="{escape(work["photo"])}" loading="lazy" decoding="async" width="640" height="480" alt=""></div>
    <div class="work-meta"><span class="work-category">{SINGULAR[category]}</span><span class="work-date">{escape(work["date"])}</span></div>
    <h3 class="work-title">{title}</h3>
    <p class="work-place">{escape(work["place"])}</p>
  </a>
</li>'''


DIALOG = '''<dialog id="work-dialog" aria-labelledby="work-dialog-title">
  <div class="work-modal-inner">
    <button type="button" class="modal-close" data-close aria-label="Закрыть карточку">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" aria-hidden="true"><path d="m6 6 12 12M18 6 6 18"/></svg>
    </button>
    <figure class="modal-figure">
      <div class="modal-picture"><img data-field="photo" alt=""></div>
      <figcaption class="modal-caption">
        <span data-field="photoCaption"></span>
        <a data-field="photoSource">Источник изображения</a>
      </figcaption>
    </figure>
    <div class="modal-copy">
      <p class="modal-meta"><span data-field="category"></span><span data-field="date"></span></p>
      <h2 id="work-dialog-title" data-field="title"></h2>
      <p class="modal-place" data-field="place"></p>
      <p class="modal-description" data-field="description"></p>
      <div class="modal-links">
        <a class="modal-source" data-field="source">Открыть публикацию</a>
        <div class="modal-extra" data-field="extraSources"></div>
      </div>
    </div>
  </div>
</dialog>'''


def render(works):
    filters = []
    for category in ("Все", *CATEGORIES):
        pressed = "true" if category == "Все" else "false"
        filters.append(
            f'<button type="button" class="archive-filter" data-category="{category}" '
            f'aria-pressed="{pressed}" aria-controls="archive-grid">{category}</button>'
        )
    cards = "\n".join(card(work) for work in works)
    return f'''<div class="archive-heading">
  <h2 id="archive-title">Архив</h2>
  <span id="archive-count" aria-live="polite" aria-atomic="true">{material_count(len(works))}</span>
</div>
<div id="archive-filters" role="group" aria-label="Фильтр по виду работы" hidden>
  {" ".join(filters)}
</div>
<ul id="archive-grid" aria-label="Работы Ксении Тороповой">
{cards}
</ul>
<div class="archive-more-wrap">
  <button type="button" id="archive-more" aria-controls="archive-grid" hidden>Показать ещё</button>
</div>
<p class="archive-journal"><a href="https://t.me/s/followmylifeflow?q=%23Ophelia_at_the_museum">Выставочные заметки в дневнике Ксении</a></p>
{DIALOG}'''


def main():
    works = json.loads((ROOT / "data/works.json").read_text(encoding="utf-8"))
    works.sort(key=lambda work: work["sortDate"], reverse=True)
    identifiers = [work["id"] for work in works]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError("Повторяющийся id в data/works.json")

    index = ROOT / "index.html"
    document = index.read_text(encoding="utf-8")
    if document.count(START) != 1 or document.count(END) != 1:
        raise ValueError("В index.html нужна одна пара маркеров ARCHIVE_START и ARCHIVE_END")
    before, remainder = document.split(START)
    _, after = remainder.split(END)
    html = before + START + "\n" + render(works) + "\n" + END + after
    data_script = "window.PORTFOLIO_WORKS = " + json.dumps(works, ensure_ascii=False, indent=2) + ";\n"
    index.write_text(html, encoding="utf-8")
    (ROOT / "portfolio-data.js").write_text(data_script, encoding="utf-8")


if __name__ == "__main__":
    main()
