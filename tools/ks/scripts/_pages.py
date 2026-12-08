"""Shared helpers for course-studio page builders."""
import html
import json
import re
import sys
from pathlib import Path

try:
    import yaml  # noqa: F401
    import markdown  # noqa: F401
except ImportError:  # pragma: no cover
    sys.exit("course-studio needs: pip install markdown pyyaml pygments  (or: pip install -r requirements.txt in the skill folder)")

ASSETS = Path(__file__).resolve().parent.parent / "assets"
FONTS = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
    '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700'
    '&family=Inter+Tight:wght@700;800;900&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">'
)

THEME_TOGGLE = ('<button type="button" class="theme-btn" data-theme-toggle aria-pressed="false">'
                'Тёмная тема</button>')

RAIL_BACK_SVG = ('<svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" '
                 'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
                 '<path d="M19 12H5"/><path d="M12 19l-7-7 7-7"/></svg>')
RAIL_PDF_SVG = ('<svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" '
                'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
                '<path d="M12 3v12"/><path d="M7 10l5 5 5-5"/><path d="M4 20h16"/></svg>')
RAIL_EXCEL_SVG = ('<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
                  'stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
                  '<rect x="3.5" y="4" width="17" height="16" rx="2.5"/>'
                  '<path d="M3.5 9.5h17"/><path d="M9.5 9.5V20"/><path d="M15 9.5V20"/></svg>')
RAIL_WARN_SVG = ('<svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" '
                 'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
                 '<path d="M12 5.5v9"/><path d="M12 18.5h.01"/></svg>')
RAIL_TOP_SVG = ('<svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" '
                'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
                '<path d="M12 19V5"/><path d="M5 12l7-7 7 7"/></svg>')
RAIL_THEME_SVG = ('<span class="theme-ico" aria-hidden="true">'
                  '<svg class="ico-moon" viewBox="0 0 24 24" width="18" height="18" fill="none" '
                  'stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
                  '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>'
                  '<svg class="ico-sun" viewBox="0 0 24 24" width="18" height="18" fill="none" '
                  'stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
                  '<circle cx="12" cy="12" r="4.5"/>'
                  '<path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2'
                  'M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></span>')

THEME_BOOT = (
    '<script>(function(){try{var t=localStorage.getItem("mdk-theme");'
    'if(t==="dark"||t==="light")document.documentElement.dataset.theme=t;}catch(e){}})();</script>'
)

THEME_SCRIPT = r"""
(function(){
  var root = document.documentElement;
  var media = matchMedia('(prefers-color-scheme: dark)');
  function current(){
    var t = root.dataset.theme;
    if(t === 'dark' || t === 'light') return t;
    return media.matches ? 'dark' : 'light';
  }
  function label(btn){
    var t = current();
    var ico = btn.querySelector('.theme-ico');
    if(ico){
      btn.setAttribute('aria-label', t === 'dark' ? 'Светлая тема' : 'Тёмная тема');
    } else {
      btn.textContent = t === 'dark' ? 'Светлая тема' : 'Тёмная тема';
    }
    btn.setAttribute('aria-pressed', t === 'dark' ? 'true' : 'false');
  }
  function refresh(){
    document.querySelectorAll('[data-theme-toggle]').forEach(label);
    window.dispatchEvent(new Event('themechange'));
  }
  function apply(t){
    if(t === 'dark' || t === 'light'){
      root.dataset.theme = t;
      try{ localStorage.setItem('mdk-theme', t); }catch(e){}
    } else {
      delete root.dataset.theme;
      try{ localStorage.removeItem('mdk-theme'); }catch(e){}
    }
    refresh();
  }
  document.querySelectorAll('[data-theme-toggle]').forEach(function(btn){
    label(btn);
    btn.addEventListener('click', function(){
      apply(current() === 'dark' ? 'light' : 'dark');
      var ico = btn.querySelector('.theme-ico');
      if(!ico) return;
      ico.classList.remove('is-spinning');
      void ico.offsetWidth;
      ico.classList.add('is-spinning');
      var stop = function(){ ico.classList.remove('is-spinning'); };
      ico.addEventListener('animationend', stop, {once: true});
      setTimeout(stop, 700);
    });
  });
  media.addEventListener('change', function(){ if(!root.dataset.theme) refresh(); });
})();
"""

TO_TOP_SCRIPT = r"""
(function(){
  var buttons = Array.prototype.slice.call(document.querySelectorAll('[data-to-top]'));
  if(!buttons.length) return;
  function toggle(){
    var on = window.scrollY > 400;
    buttons.forEach(function(btn){ btn.classList.toggle('is-visible', on); });
  }
  buttons.forEach(function(btn){
    btn.addEventListener('click', function(){
      var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
      window.scrollTo({top: 0, behavior: reduce ? 'auto' : 'smooth'});
    });
  });
  addEventListener('scroll', toggle, {passive: true});
  toggle();
})();
"""

SIDEBAR_SCRIPT = r"""
(function(){
  var toggle = document.querySelector('[data-toc-toggle]');
  var side = document.getElementById('lessonToc');
  var backdrop = document.querySelector('.toc-backdrop');
  if(!toggle || !side) return;
  function drawer(open){
    side.classList.toggle('is-open', open);
    if(backdrop) backdrop.classList.toggle('is-open', open);
    toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    document.body.style.overflow = open ? 'hidden' : '';
  }
  toggle.addEventListener('click', function(){ drawer(!side.classList.contains('is-open')); });
  if(backdrop) backdrop.addEventListener('click', function(){ drawer(false); });
  side.querySelectorAll('a').forEach(function(a){ a.addEventListener('click', function(){ drawer(false); }); });
  addEventListener('keydown', function(e){ if(e.key === 'Escape') drawer(false); });
})();
"""

SLIDER_SCRIPT = r"""
(function(){
  document.querySelectorAll('[data-slider]').forEach(function(slider){
    var track = slider.querySelector('[data-slider-track]');
    var slides = track ? Array.prototype.slice.call(track.children) : [];
    var counter = slider.querySelector('[data-slider-counter]');
    var prev = slider.querySelector('[data-slider-prev]');
    var next = slider.querySelector('[data-slider-next]');
    if(!track || slides.length < 2) return;
    function current(){
      var best = 0, dist = Infinity;
      slides.forEach(function(slide, i){
        var d = Math.abs(slide.offsetLeft - track.scrollLeft);
        if(d < dist){ dist = d; best = i; }
      });
      return best;
    }
    function update(){
      if(counter) counter.textContent = (current() + 1) + ' / ' + slides.length;
    }
    function go(delta){
      var i = Math.max(0, Math.min(slides.length - 1, current() + delta));
      var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
      track.scrollTo({left: slides[i].offsetLeft, behavior: reduce ? 'auto' : 'smooth'});
    }
    if(prev) prev.addEventListener('click', function(){ go(-1); });
    if(next) next.addEventListener('click', function(){ go(1); });
    track.addEventListener('scroll', function(){
      clearTimeout(track._sliderTimer);
      track._sliderTimer = setTimeout(update, 80);
    }, {passive: true});
    update();
  });
})();
"""

# Preset identities for the four built-in courses (matched by slug). course.json can override any of these.
KNOWN = {
    "dsa": {"code": "DSA", "accent": "#D04A28", "tint": "#F4E1D8", "accentDark": "#F06A45", "tintDark": "#3A2219"},
    "system-design": {"code": "SD", "accent": "#0077D6", "tint": "#D9E7EE", "accentDark": "#3B9BFF", "tintDark": "#15293A"},
    "javascript-deeply": {"code": "JS", "accent": "#9A7300", "tint": "#EDE5D2", "accentDark": "#D6A520", "tintDark": "#2E2814"},
    "low-level-design": {"code": "LLD", "accent": "#8E5BC8", "tint": "#EBE0EC", "accentDark": "#B184F0", "tintDark": "#2C2236"},
}
FALLBACK = {"accent": "#2F6F5E", "tint": "#DDEBE5", "accentDark": "#5CC4A4", "tintDark": "#18302A"}


def esc(s) -> str:
    return html.escape("" if s is None else str(s))


SITE_MARK_SVG = (
    '<svg viewBox="0 0 40 40" role="img" aria-hidden="true">'
    '<rect width="40" height="40" rx="10" fill="#1D2130"/>'
    '<g fill="none" stroke="#7C9BFF" stroke-width="1.9" stroke-linecap="round" '
    'stroke-linejoin="round" opacity=".62">'
    '<path d="M9 27.5 20 32l11-4.5"/><path d="M9 23.5 20 28l11-4.5"/>'
    '</g>'
    '<path d="M12 12.5v10.1h3.2v-6.2l4.8 3.8 4.8-3.8v6.2H28V12.5h-3.1L20 16.4l-4.9-3.9z" '
    'fill="#F7F4EE"/>'
    '</svg>'
)


def _nav_item(label: str, href: str = "", active: bool = False, link_active: bool = False) -> str:
    if active and not link_active:
        return f'<span class="nav-item is-active" aria-current="page">{label}</span>'
    cls = "nav-item is-active" if active else "nav-item"
    current = ' aria-current="page"' if active else ""
    return f'<a class="{cls}" href="{esc(href)}" data-site-link{current}>{label}</a>'


def topbar(kind: str, home: str = "index.html", year: str = "", course: str = "",
           pdf: bool = False, excel: str = "", toc: bool = False) -> str:
    """Fixed site bar shared by the landing, year, plan and lesson pages."""
    if kind == "year":
        nav = (_nav_item("Курсы", home) + '<span class="nav-sep" aria-hidden="true">›</span>'
               + _nav_item("Предметы", active=True))
    elif kind == "course":
        nav = (_nav_item("Курсы", home) + '<span class="nav-sep" aria-hidden="true">›</span>'
               + _nav_item("Предметы", year) + '<span class="nav-sep" aria-hidden="true">›</span>'
               + _nav_item("Занятия", active=True))
    elif kind == "lesson":
        nav = (_nav_item("Курсы", home) + '<span class="nav-sep" aria-hidden="true">›</span>'
               + _nav_item("Предметы", year) + '<span class="nav-sep" aria-hidden="true">›</span>'
               + _nav_item("Занятия", course))
    else:
        nav = _nav_item("Курсы", active=True)

    tools = ""
    if pdf:
        tools += ('<button type="button" class="topbar-btn" data-pdf title="Экспорт в PDF" '
                  'aria-label="Экспорт в PDF, откроется окно печати">'
                  + RAIL_PDF_SVG + '<span>PDF</span></button>')
    if excel:
        tools += (f'<a class="topbar-btn" href="{esc(excel)}" download title="Скачать план в Excel" '
                  f'aria-label="Скачать учебный план в Excel">'
                  + RAIL_EXCEL_SVG + '<span>Excel</span></a>')
    tools += ('<button type="button" class="topbar-btn topbar-theme" data-theme-toggle '
              'aria-pressed="false" title="Смена темы" aria-label="Смена темы">'
              + RAIL_THEME_SVG + '</button>')

    toc_btn = ""
    if toc:
        toc_btn = ('<button type="button" class="toc-toggle" data-toc-toggle '
                   'aria-controls="lessonToc" aria-expanded="false" '
                   'aria-label="Открыть содержание занятия">'
                   '<span></span><span></span><span></span></button>')

    return (
        '<header class="site-topbar">'
        f'<div class="topbar-left">{toc_btn}'
        f'<a class="site-brand" href="{esc(home)}" data-site-link aria-label="Material, на главную">'
        f'<span class="site-mark">{SITE_MARK_SVG}</span>'
        '<span class="site-name">Material</span></a></div>'
        f'<nav class="site-nav" aria-label="Разделы сайта">{nav}</nav>'
        f'<div class="topbar-tools">{tools}</div>'
        '</header>'
        '<button type="button" class="to-top" data-to-top title="К началу страницы" '
        'aria-label="К началу страницы">' + RAIL_TOP_SVG + '</button>'
    )


def rail(back: str = "", pdf: bool = False, excel: str = "", warn: bool = False) -> str:
    """Fixed left-edge control rail shared by plans, year pages and lessons.

    The back arrow is present on every page except the landing, its label is
    «Вернуться обратно». PDF export is a lesson control, Excel export belongs to
    the discipline plan, and the progress warning appears on lectures only.
    """
    top = ""
    if back:
        top = (f'<a class="rail-btn" href="{esc(back)}" data-tip="Вернуться обратно" '
               f'aria-label="Вернуться обратно">{RAIL_BACK_SVG}</a>')
    bottom = ""
    if pdf:
        bottom += ('<button type="button" class="rail-btn" data-pdf data-tip="Экспорт в PDF" '
                   'aria-label="Экспорт в PDF, откроется окно печати">' + RAIL_PDF_SVG + '</button>')
    if excel:
        bottom += (f'<a class="rail-btn" href="{esc(excel)}" download data-tip="Скачать план в Excel" '
                   f'aria-label="Скачать учебный план в Excel">{RAIL_EXCEL_SVG}</a>')
    if warn:
        bottom += ('<button type="button" class="rail-btn rail-warn" data-warn '
                   'data-tip="Предупреждение о прогрессе" aria-label="Предупреждение о прогрессе">'
                   + RAIL_WARN_SVG + '</button>')
    bottom += ('<button type="button" class="rail-btn rail-top" data-to-top '
               'data-tip="К началу страницы" aria-label="К началу страницы">'
               + RAIL_TOP_SVG + '</button>')
    bottom += ('<button type="button" class="rail-btn" data-theme-toggle aria-pressed="false" '
               'data-tip="Смена темы" aria-label="Смена темы">' + RAIL_THEME_SVG + '</button>')
    return (f'<nav class="edge-rail" aria-label="Навигация по странице">{top}'
            f'<span class="rail-grow" aria-hidden="true"></span>{bottom}</nav>')


def code_class(code) -> str:
    n = len(str(code or ""))
    if n <= 2:
        return ""
    if n <= 4:
        return "code-md"
    if n <= 7:
        return "code-lg"
    return "code-xl"


def is_cards(course: dict) -> bool:
    """A course without lectures and practicals: the plan is a set of sections."""
    return str(course.get("format", "")).lower() == "cards"


def is_individual_project(ch: dict) -> bool:
    """A chapter that belongs to the individual project at the end of a course."""
    if ch.get("project"):
        return True
    return "индивидуальн" in str(ch.get("title", "")).lower()


def short_title(ch: dict, project: bool = False) -> str:
    """The topic without the «Лекция N.» or «Практика N.» prefix."""
    title = re.sub(r"^(?:Лекция|Практика)\s+\d+\.\s*", "", str(ch.get("title", ""))).strip()
    if project:
        title = re.sub(r"^Индивидуальный проект[:\s]*", "", title, flags=re.I).strip()
        title = re.sub(r"\bиндивидуального проекта\b", "проекта", title, flags=re.I).strip()
        if title:
            title = title[0].upper() + title[1:]
    return title


def plan_title(ch: dict, project_no: int, project: bool = False) -> str:
    """The title shown in the syllabus cards and the Excel plan."""
    if not project:
        return str(ch.get("title", ""))
    rest = short_title(ch, True)
    if rest:
        return f"Индивидуальный проект {project_no}. {rest}"
    return f"Индивидуальный проект {project_no}"


def lesson_slots(chapters) -> int:
    """Total lesson slots: a 180-minute chapter counts as two slots of 90 minutes each."""
    total = 0
    for ch in chapters or []:
        if ch.get("pinned"):
            continue
        total += max(1, round(int(ch.get("minutes") or 90) / 90))
    return total


def plural_sections(n: int) -> str:
    """Correct Russian plural form of «раздел» for a count."""
    n = abs(int(n)) % 100
    if 11 <= n <= 14:
        return "разделов"
    n %= 10
    if n == 1:
        return "раздел"
    if n in (2, 3, 4):
        return "раздела"
    return "разделов"


def plural_lessons(n: int) -> str:
    """Correct Russian plural form of «занятие» for a count."""
    n = abs(int(n)) % 100
    if 11 <= n <= 14:
        return "занятий"
    n %= 10
    if n == 1:
        return "занятие"
    if n in (2, 3, 4):
        return "занятия"
    return "занятий"


def load_course(path: Path) -> dict:
    c = json.loads(path.read_text(encoding="utf-8"))
    base = dict(FALLBACK)
    base.update(KNOWN.get(c.get("slug", ""), {}))
    base.update({k: v for k, v in c.items() if v is not None})
    base.setdefault("code", c.get("slug", "")[:3].upper())
    return base


def find_course_json(start: Path):
    for p in [start, *start.parents][:5]:
        f = p / "course.json"
        if f.exists():
            return f
    return None


def accent_vars(c: dict) -> str:
    return (f"--course-accent:{c['accent']};--course-tint:{c['tint']};"
            f"--course-accent-dark:{c.get('accentDark', c['accent'])};--course-tint-dark:{c.get('tintDark', c['tint'])};")


def page(title: str, body: str, style_vars: str = "", extra_css: str = "", script: str = "") -> str:
    css = (ASSETS / "notes.css").read_text(encoding="utf-8")
    return f"""<!doctype html>
<html lang="ru" style="{style_vars}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
{THEME_BOOT}
{FONTS}
<style>
{css}
{extra_css}
</style>
</head>
<body>
{body}
<script>{THEME_SCRIPT}{TO_TOP_SCRIPT}{SIDEBAR_SCRIPT}{SLIDER_SCRIPT}{script}</script>
</body>
</html>
"""
