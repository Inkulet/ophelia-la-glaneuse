#!/usr/bin/env python3
"""Rebuild both portfolio pages and the data for their detail dialogs."""

import json
from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
COLLECTIONS = {
    "Лекции": "lectures",
    "Выставки": "exhibitions",
    "Научные работы": "research",
    "Экскурсии": "tours",
    "Фотосессии": "photoshoots",
}
WORK_TYPES = {
    "Лекции": "Лекция", "Выставки": "Выставка", "Научные работы": "Научная работа",
    "Экскурсии": "Экскурсия", "Фотосессии": "Фотосессия", "Проекты": "Проект",
}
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


def card(work, heading):
    category = work["category"]
    title = escape(work["title"])
    return f'''<li class="archive-item" data-category="{category}">
  <a class="work-card" data-work="{escape(work["id"])}" data-category="{category}" href="{escape(work["source"])}">
    <div class="work-cover"><img src="{escape(work["photo"])}" loading="lazy" decoding="async" width="640" height="480" alt=""></div>
    <div class="work-meta"><span class="work-category">{escape(work.get("format", WORK_TYPES[category]))}</span><span class="work-date">{escape(work["date"])}</span></div>
    <{heading} class="work-title">{title}</{heading}>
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


def render_collection(category, section_id, works, *, standalone=False):
    heading, card_heading = ("h1", "h2") if standalone else ("h2", "h3")
    layout = " text-collection" if section_id in {"lectures", "research", "tours"} else ""
    cards = "\n".join(card(work, card_heading) for work in works)
    note = ""
    if section_id == "exhibitions":
        note = ('\n<p class="archive-journal"><a href="https://t.me/s/followmylifeflow?q=%23Ophelia_at_the_museum">'
                'Выставочные заметки в дневнике Ксении</a></p>')
    return f'''<section id="{section_id}" class="layout-width archive-section{layout}" aria-labelledby="{section_id}-title">
<div class="archive-heading">
  <{heading} id="{section_id}-title">{category}</{heading}>
  <span class="collection-count">{material_count(len(works))}</span>
</div>
<ul class="work-grid" aria-labelledby="{section_id}-title">
{cards}
</ul>{note}
</section>'''


def update_page(filename, markup):
    page = ROOT / filename
    document = page.read_text(encoding="utf-8")
    if document.count(START) != 1 or document.count(END) != 1:
        raise ValueError(f"В {filename} нужна одна пара маркеров ARCHIVE_START и ARCHIVE_END")
    before, remainder = document.split(START)
    _, after = remainder.split(END)
    page.write_text(before + START + "\n" + markup + "\n" + DIALOG + "\n" + END + after, encoding="utf-8")


def main():
    works = json.loads((ROOT / "data/works.json").read_text(encoding="utf-8"))
    works.sort(key=lambda work: work["sortDate"], reverse=True)
    identifiers = [work["id"] for work in works]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError("Повторяющийся id в data/works.json")

    groups = {category: [] for category in WORK_TYPES}
    for work in works:
        groups[work["category"]].append(work)
    home_sections = [render_collection(category, section_id, groups[category])
                     for category, section_id in COLLECTIONS.items()]
    update_page("index.html", "\n".join(['<div id="archive">', *home_sections, '</div>']))
    update_page("projects.html", render_collection("Проекты", "projects", groups["Проекты"], standalone=True))
    data_script = "window.PORTFOLIO_WORKS = " + json.dumps(works, ensure_ascii=False, indent=2) + ";\n"
    (ROOT / "portfolio-data.js").write_text(data_script, encoding="utf-8")


if __name__ == "__main__":
    main()
