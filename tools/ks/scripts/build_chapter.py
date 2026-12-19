#!/usr/bin/env python3
"""Build a chapter (or a notes page) from Markdown into a styled HTML page that
embeds its Anatomy figures.

Usage:
    python3 build_chapter.py <chapter.md> [out.html]

Default output: <chapter dir>/../../dist/<chapter-dir-name>.html when the chapter
lives in courses/<slug>/chapters/<nn-slug>/, else next to the Markdown.

Markdown conventions (see references/writing.md §5):
  front matter   --- yaml ---  (title, dek, chapter, minutes, level, glyph, outcomes, kind)
  ## headings    numbered automatically, listed in the table of contents
  > [!INTUITION] / [!PITFALL] / [!INTERVIEW] / [!KEY] / [!TRADEOFF]   callouts
  > [!CHECK] Question text   (body = answer)   collapsible self-check
  > [!RECAP]                                   dark recap block
  ::figure <fig-id> | caption                  an Anatomy figure from figures/<fig-id>/
  ::gate Question? ... ::/gate                 reveal this part of a lecture after a click
"""
import base64
import html
import gzip
import json
import random
import re
import sys
from pathlib import Path

import markdown
import yaml
from pygments.formatters import HtmlFormatter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pages import accent_vars, esc, find_course_json, is_cards, load_course, page, topbar, FALLBACK, ASSETS  # noqa: E402
from availability import is_open, load_availability  # noqa: E402

SHADER_JS = (ASSETS / "shader.js").read_text(encoding="utf-8")

CALLOUT_LABELS = {
    "INTUITION": "Главная мысль", "PITFALL": "Типичная ошибка", "INTERVIEW": "На практике",
    "KEY": "Ключевая идея", "NOTE": "Примечание", "TRADEOFF": "Компромисс", "RECAP": "Итоги",
}
MD_EXT = ["tables", "fenced_code", "codehilite", "sane_lists", "attr_list", "md_in_html", "smarty"]
MD_CFG = {"codehilite": {"guess_lang": False, "css_class": "codehilite"},
          "smarty": {"smart_dashes": False}}  # never turn -- / --- into en/em dashes


def md(text: str) -> str:
    return markdown.markdown(text, extensions=MD_EXT, extension_configs=MD_CFG)


DASHES = ("\u2014", "\u2015", "&mdash;")  # em dash, horizontal bar, entity


def dash_lines(src: str):
    """Line numbers outside code (fences and `inline`) that contain an em dash or a ' -- ' stand-in."""
    out, fence = [], False
    for n, line in enumerate(src.split("\n"), 1):
        if line.lstrip().startswith("```"):
            fence = not fence
            continue
        text = re.sub(r"`[^`]*`", "", line)
        if not fence and (any(d in text for d in DASHES) or " -- " in text):
            out.append(n)
    return out


def split_front(src: str):
    m = re.match(r"\s*---\s*\n(.*?)\n---\s*\n", src, re.S)
    if not m:
        return {}, src
    return yaml.safe_load(m.group(1)) or {}, src[m.end():]


def find_figure(fig_dir: Path):
    """Return (dark_html, light_html) paths for an Anatomy figure folder, or (None, None)."""
    if not fig_dir.is_dir():
        return None, None
    pages = sorted(p for p in fig_dir.glob("*.html") if not p.name.startswith("_"))
    light = next((p for p in pages if p.stem.endswith("-light")), None)
    dark = next((p for p in pages if not p.stem.endswith("-light")), None)
    return dark or light, light or dark


# The frame's color-scheme must match the figure's root, or Chrome paints an opaque canvas behind it.
IFRAME_FIX = ("<style>html{color-scheme:__T__!important}html,body{background:transparent!important;margin:0!important}.iso-page{margin:6px auto 4px!important}</style>"
              "<script>window.__errs=[];addEventListener('error',function(e){__errs.push(String(e.message))});</script>")


def figure_dir(fid: str, base: Path) -> Path:
    """figures/<id>/ next to the chapter, else in any other chapter of the same course (for reuse in notes)."""
    local = base / "figures" / fid
    if local.is_dir():
        return local
    for root in [base.parent, base.parent.parent]:
        for d in sorted(root.glob(f"*/figures/{fid}")) + sorted(root.glob(f"chapters/*/figures/{fid}")):
            if d.is_dir():
                return d
    return local


def video_html(name: str, title: str, base: Path, n: int) -> str:
    """An explainer video: a VK iframe for an http(s) URL, or a local MP4 for previews.

    The visible caption is intentionally omitted; the second directive argument is only
    the accessible title (and the VK upload title, e.g. "1. Процесс разработки ПО").
    """
    label = title or "Видео занятия"
    if re.match(r"^https?://", name, re.I) or name.lower().endswith((".html", ".htm")):
        local_html = not re.match(r"^https?://", name, re.I)
        src = f"media/{Path(name).name}" if local_html else name
        cls = "video-figure recap-figure" if local_html else "video-figure"
        return (f'<figure class="{cls}">'
                f'<div class="video-frame"><iframe src="{esc(src)}" title="{esc(label)}" '
                f'loading="lazy" allow="autoplay; encrypted-media; fullscreen; picture-in-picture" '
                f'allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div></figure>')
    safe = Path(name).name
    course_root = base.parents[1] if len(base.parents) > 1 else base
    media = course_root / "media"
    poster = media / f"{Path(safe).stem}.jpg"
    if not (media / safe).is_file():
        print(f"WARNING: video not found: {media / safe}")
    poster_attr = f' poster="media/{esc(poster.name)}"' if poster.is_file() else ""
    return (f'<figure class="video-figure">'
            f'<div class="video-frame"><video controls preload="metadata" playsinline '
            f'aria-label="{esc(label)}"{poster_attr}>'
            f'<source src="media/{esc(safe)}" type="video/mp4">'
            f'<a href="media/{esc(safe)}">Скачать видео</a></video></div></figure>')


def figure_html(fid: str, caption: str, n: int, base: Path, figures: list) -> str:
    fdir = figure_dir(fid, base)
    dark, light = find_figure(fdir)
    # the Anatomy card already carries "Fig n", a title and its own caption; ours is an optional lead-in
    cap = f'<figcaption>{md(caption)[3:-4]}</figcaption>' if caption else ""
    if not dark:
        brief = fdir / "brief.md"
        what = ""
        if brief.exists():
            first = [l for l in brief.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
            what = esc(first[0][:220]) if first else ""
        figures.append({"id": fid, "status": "pending"})
        return (f'<div class="figure pending" data-fig="{esc(fid)}"><span class="fig-no">Рис. {n} · готовится</span>'
                f'<p><b>{esc(fid)}</b>{": " + what if what else ""}</p>'
                f'{"<p>" + esc(caption) + "</p>" if caption else ""}</div>')
    figures.append({"id": fid, "status": "built", "dark": dark.name, "light": light.name})
    # both themes are embedded; the page script picks one and sizes the frame to its content
    # gzip+base64: small, and keeps the figure's markup and scripts away from the chapter's parser.
    # Anatomy's two theme pages usually differ only in data-theme, so one copy serves both.
    d_txt, l_txt = dark.read_text(encoding="utf-8"), light.read_text(encoding="utf-8")
    pack = lambda t: base64.b64encode(gzip.compress(t.encode(), 9, mtime=0)).decode()
    if l_txt.replace('data-theme="light"', 'data-theme="dark"') == d_txt:
        attrs = f'data-one="{pack(d_txt)}"'
    else:
        attrs = f'data-dark="{pack(d_txt)}" data-light="{pack(l_txt)}"'
    return (f'<figure class="figure" data-fig="{esc(fid)}" {attrs}>'
            f'<iframe title="Figure {n}: {esc(fid)}" scrolling="no"></iframe>'
            f"{cap}</figure>")


FIG_SCRIPT = r"""
(function(){
  var FIX = __FIX__;
  function size(f){ try{ var d=f.contentDocument; if(!d||!d.body) return;
    f.style.height = Math.max(d.documentElement.scrollHeight, d.body.scrollHeight) + 'px'; }catch(e){} }
  function load(fig){
    var t='light'; if(fig.dataset.loaded===t) return; fig.dataset.loaded=t;
    var f=fig.querySelector('iframe'), one=fig.getAttribute('data-one');
    var b=atob(one || fig.getAttribute('data-light')), bytes=Uint8Array.from(b, function(c){return c.charCodeAt(0)});
    f.style.colorScheme = 'light';
    new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).text().then(function(html){
      if (one) html = html.split('data-theme="dark"').join('data-theme="light"');
      html = html.replace('</head>', FIX.split('__T__').join('light') + '</head>');
      f.srcdoc = html;
    });
    f.onload=function(){ size(f); setTimeout(function(){size(f)},300); setTimeout(function(){size(f)},1200);
      try{ new ResizeObserver(function(){size(f)}).observe(f.contentDocument.body); }catch(e){} };
  }
  var figs=[].slice.call(document.querySelectorAll('figure.figure'));
  var io = 'IntersectionObserver' in window ? new IntersectionObserver(function(es){ es.forEach(function(e){ if(e.isIntersecting){ load(e.target); io.unobserve(e.target);} }); }, {rootMargin:'600px'}) : null;
  figs.forEach(function(f){ io ? io.observe(f) : load(f); });
  addEventListener('resize', function(){ figs.forEach(function(f){ var i=f.querySelector('iframe'); if(f.dataset.loaded) size(i); }); });
})();
"""


GATE_SCRIPT = r"""
(function(){
  var steps = [].slice.call(document.querySelectorAll('.gate-step'));
  if(!steps.length) return;
  function syncPager(){
    var done = steps.every(function(step){ return !step.hidden; });
    document.documentElement.classList.toggle('gated', !done);
  }
  function open(step){
    var button = step.querySelector('.gate-btn');
    var body = step.querySelector('.gate-content');
    if(button){ button.hidden = true; button.setAttribute('aria-expanded', 'true'); }
    if(body) body.hidden = false;
    step.classList.add('open');
    var next = steps[steps.indexOf(step) + 1];
    if(next) next.hidden = false;
    syncPager();
    if(window.__readProgress) window.__readProgress();
    window.dispatchEvent(new Event('resize'));
    return next;
  }
  function openAll(){
    steps.forEach(function(step){ step.hidden = false; open(step); });
  }
  steps.forEach(function(step, i){
    step.hidden = i > 0;
    var button = step.querySelector('.gate-btn');
    if(button) button.addEventListener('click', function(){ open(step); });
  });
  syncPager();
  window.dispatchEvent(new Event('resize'));
  document.querySelectorAll('.toc a[href^="#"], .prose a[href^="#"]').forEach(function(a){
    a.addEventListener('click', openAll);
  });
  if(location.hash) openAll();
})();
"""

GATE_NOSCRIPT = ('<noscript><style>.gate-step[hidden],.gate-content[hidden]{display:block!important}'
                 '.gate-btn{display:none!important}</style></noscript>')

QUIZ_NOSCRIPT = ('<noscript><style>.quiz-q[hidden]{display:block!important}'
                 '.quiz-actions{display:none!important}</style></noscript>')


READ_PROGRESS_HTML = (
    '<div class="lesson-progress read-progress" role="progressbar" aria-label="Прогресс чтения" '
    'aria-valuemin="0" aria-valuemax="100" aria-valuenow="0">'
    '<div class="lesson-progress-head"><b>Прогресс</b><span data-progress-value>0%</span></div>'
    '<div class="lesson-progress-track"><span data-progress-fill></span></div></div>'
)

READ_SCRIPT = r"""
(function(){
  var bar=document.querySelector('.lesson-progress');
  var links=[].slice.call(document.querySelectorAll('.side-toc a'));
  var heads=links.map(function(a){
    var id=a.getAttribute('href')||''; return id.charAt(0)==='#'?document.getElementById(id.slice(1)):null;
  });
  if(!bar && !links.length) return;
  var fill=bar?bar.querySelector('[data-progress-fill]'):null;
  var value=bar?bar.querySelector('[data-progress-value]'):null;
  var ticking=false, maxPct=0, unlocked=-1, total=heads.length;
  var free=!!document.querySelector('.side-toc[data-free]');
  function setLocks(current){
    links.forEach(function(a,i){
      var locked = i > current;
      a.classList.toggle('is-locked', locked);
      if(locked){
        a.setAttribute('aria-disabled','true');
        a.setAttribute('tabindex','-1');
      } else {
        a.removeAttribute('aria-disabled');
        a.removeAttribute('tabindex');
      }
    });
  }
  links.forEach(function(a){
    a.addEventListener('click', function(e){
      if(!a.classList.contains('is-locked')) return;
      e.preventDefault();
      e.stopImmediatePropagation();
    }, true);
  });
  links.forEach(function(a){
    a.addEventListener('click', function(){
      if(!free || a.classList.contains('is-locked')) return;
      var href=a.getAttribute('href')||'';
      if(href.charAt(0)!=='#') return;
      function settle(){
        var el=document.getElementById(href.slice(1));
        if(!el) return;
        var y=el.getBoundingClientRect().top+window.scrollY-topOffset();
        window.scrollTo(0, Math.max(0, y));
        active();
      }
      setTimeout(settle, 450);
      setTimeout(settle, 1100);
    });
  });
  function topOffset(){
    return (parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--topbar-h'))||64)+42;
  }
  function visible(i){
    var h=heads[i];
    return !!(h && h.offsetParent!==null && h.getBoundingClientRect().height>0);
  }
  function sectionStats(){
    var y=window.scrollY+topOffset(), passed=0, current=-1, reached=-1;
    var viewBottom=window.scrollY+window.innerHeight-40;
    for(var i=0;i<heads.length;i++){
      if(!visible(i)) continue;
      var at=heads[i].getBoundingClientRect().top+window.scrollY;
      if(at<=y){ passed++; current=i; }
      if(at<=viewBottom) reached=i;
    }
    if(current<0){
      for(var j=0;j<heads.length;j++){
        if(visible(j)){ current=j; break; }
      }
    }
    var max=document.documentElement.scrollHeight-window.innerHeight;
    if(max>0 && window.scrollY>=max-2){
      var allVisible=true;
      for(var k=0;k<heads.length;k++){ if(!visible(k)){ allVisible=false; break; } }
      if(allVisible) return {passed:total,current:total-1,reached:total-1};
    }
    return {passed:passed,current:current,reached:reached};
  }
  function update(){
    if(!bar) return;
    var st=sectionStats();
    var pct=total?Math.min(100,st.passed/total*100):0;
    if(pct>maxPct) maxPct=pct;
    fill.style.width=maxPct.toFixed(2)+'%';
    value.textContent=Math.round(maxPct)+'%';
    bar.setAttribute('aria-valuenow', String(Math.round(maxPct)));
  }
  function active(){
    if(!links.length) return;
    var st=sectionStats();
    if(st.current<0) return;
    if(!free){
      var target=Math.max(st.reached, st.current);
      if(target>unlocked) unlocked=target;
      setLocks(unlocked);
    }
    links.forEach(function(a,i){ a.classList.toggle('is-active', i===st.current); });
  }
  function onScroll(){ if(ticking) return; ticking=true;
    requestAnimationFrame(function(){update();active();ticking=false;}); }
  addEventListener('scroll',onScroll,{passive:true});
  addEventListener('resize',onScroll);
  window.__readProgress = update;
  update();
  active();
})();
"""

PDF_SCRIPT = r"""
(function(){
  document.querySelectorAll('[data-pdf]').forEach(function(button){
    button.addEventListener('click',function(){ window.print(); });
  });
})();
"""

CHECKLIST_SCRIPT = r"""
(function(){
  document.querySelectorAll('.work-checklist input[type="checkbox"]').forEach(function(cb){
    cb.addEventListener('change', function(){
      if(!cb.checked) return;
      var row = cb.closest('tr');
      row.querySelectorAll('input[type="checkbox"]').forEach(function(other){
        if(other !== cb) other.checked = false;
      });
    });
  });
})();
"""

RECAP_SCRIPT = r"""
(function(){
  window.addEventListener('message', function(ev){
    var d = ev.data;
    if(!d || d.source !== 'lecture-recap' || d.type !== 'expanded') return;
    var frames = document.querySelectorAll('.recap-figure iframe');
    for(var i = 0; i < frames.length; i++){
      if(frames[i].contentWindow !== ev.source) continue;
      var fig = frames[i].closest('.recap-figure');
      if(fig) fig.classList.toggle('is-expanded', !!d.value);
      break;
    }
  });
})();
"""

REVEAL_SCRIPT = r"""
(function(){
  if(!('IntersectionObserver' in window)) return;
  if(matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var prose = document.querySelector('article.prose');
  if(!prose) return;
  var vh = window.innerHeight || 800;
  var io = new IntersectionObserver(function(entries){
    entries.forEach(function(en){
      if(en.isIntersecting){ en.target.classList.add('in'); io.unobserve(en.target); }
    });
  }, {threshold: .06, rootMargin: '0px 0px -4% 0px'});
  function add(el){
    if(!el || el.nodeType !== 1) return;
    if(el.classList.contains('gate-step') || el.classList.contains('gate-action')) return;
    if(el.classList.contains('quiz')) return;
    var hidden = el.closest('[hidden]');
    if(!hidden && el.getBoundingClientRect().top < vh * .82) return;
    el.classList.add('reveal');
    io.observe(el);
  }
  [].slice.call(prose.children).forEach(add);
  prose.querySelectorAll('.gate-content > *').forEach(function(el){
    var step = el.closest('.gate-step');
    if(step && !step.hidden) return;
    add(el);
  });
})();
"""

QUIZ_MODALS_HTML = r"""
<div class="modal" data-modal="warn" hidden>
  <div class="modal-card" role="dialog" aria-modal="true" aria-labelledby="warn-title">
    <button type="button" class="modal-close" data-modal-close aria-label="Закрыть">×</button>
    <h2 id="warn-title">Внимание</h2>
    <p>Если обновить страницу, прогресс прохождения обнулится: отвеченные вопросы сбросятся, таймеры начнутся заново.</p>
    <button type="button" class="modal-ok" data-modal-close>Понятно</button>
  </div>
</div>
"""

QUIZ_SCRIPT = r"""
(function(){
  var activeMs = 0, lastTick = performance.now(), visible = !document.hidden;
  function tick(){ var now = performance.now(); if(visible) activeMs += now - lastTick; lastTick = now; }
  document.addEventListener('visibilitychange', function(){ tick(); visible = !document.hidden; lastTick = performance.now(); });
  function viewingMs(){ tick(); return activeMs; }
  function fmt(ms){ var s = Math.max(0, Math.round(ms/1000)); var h = Math.floor(s/3600), m = Math.floor(s%3600/60), r = s%60;
    return (h ? h + ':' : '') + String(m).padStart(2,'0') + ':' + String(r).padStart(2,'0'); }
  function norm(s){ return String(s||'').trim().toLowerCase().replace(/\u0451/g,'\u0435').replace(/\s+/g,' '); }
  var warnModal = document.querySelector('[data-modal="warn"]');

  function openModal(modal){ if(!modal) return; modal.hidden = false; document.documentElement.classList.add('modal-open');
    var field = modal.querySelector('input'); if(field) setTimeout(function(){ field.focus(); }, 30); }
  function closeModal(modal){ if(!modal) return; modal.hidden = true;
    if(!document.querySelector('.modal:not([hidden])')) document.documentElement.classList.remove('modal-open'); }
  document.querySelectorAll('[data-modal-close]').forEach(function(b){ b.addEventListener('click', function(){ closeModal(b.closest('.modal')); }); });
  document.querySelectorAll('.modal').forEach(function(m){ m.addEventListener('mousedown', function(e){ if(e.target === m) closeModal(m); }); });
  document.addEventListener('keydown', function(e){ if(e.key === 'Escape'){ document.querySelectorAll('.modal:not([hidden])').forEach(closeModal); } });
  document.querySelectorAll('[data-warn]').forEach(function(b){ b.addEventListener('click', function(){ openModal(warnModal); }); });

  function questionCorrect(q){
    if(q.dataset.type === 'short'){
      var input = q.querySelector('.short-answer'); if(!input) return false;
      var answers = []; try { answers = JSON.parse(input.getAttribute('data-answers') || '[]'); } catch(e) {}
      var value = norm(input.value); if(!value) return false;
      return answers.some(function(a){ return norm(a) === value; });
    }
    if(q.dataset.type === 'multi'){
      var chosen = q.querySelectorAll('input[type=checkbox]:checked');
      var need = Number(q.dataset.correct || 0);
      if(!need || chosen.length !== need) return false;
      return Array.prototype.every.call(chosen, function(i){ return i.hasAttribute('data-ok'); });
    }
    var chosen = q.querySelector('input[type=radio]:checked');
    return !!(chosen && chosen.hasAttribute('data-ok'));
  }

  function hasAnswer(q){
    if(q.dataset.type === 'short'){ var input = q.querySelector('.short-answer'); return !!(input && input.value.trim()); }
    return q.querySelectorAll('input[type=radio]:checked,input[type=checkbox]:checked').length > 0;
  }
  function paintPicked(q){
    q.querySelectorAll('.opt').forEach(function(o){
      var i = o.querySelector('input');
      o.classList.toggle('picked', !!(i && i.checked));
    });
  }
  function paintChoices(q){
    q.querySelectorAll('.opt').forEach(function(o){
      var i = o.querySelector('input');
      o.classList.toggle('picked', !!(i && i.checked));
      o.classList.toggle('correct', !!(i && i.hasAttribute('data-ok')));
    });
  }
  function lock(q){
    q.querySelectorAll('input').forEach(function(i){ i.disabled = true; });
  }

  function resetQuiz(quiz){
    quiz.querySelectorAll('input').forEach(function(i){
      if(i.type === 'checkbox' || i.type === 'radio') i.checked = false;
      else i.value = '';
      i.disabled = false;
    });
    quiz.querySelectorAll('.opt').forEach(function(o){ o.classList.remove('picked', 'correct'); });
    quiz.querySelectorAll('.quiz-q').forEach(function(q){
      q.classList.remove('ok', 'bad', 'missing');
      delete q.dataset.answered;
    });
    quiz.querySelectorAll('.quiz-why').forEach(function(w){ w.hidden = true; });
    quiz.querySelectorAll('[data-note]').forEach(function(n){ n.hidden = true; n.textContent = ''; });
    quiz.querySelectorAll('[data-answer]').forEach(function(b){ b.hidden = false; b.disabled = false; });
    var note = quiz.querySelector('[data-quiz-note]');
    if(note){ note.hidden = true; note.textContent = ''; }
    var card = quiz.querySelector('[data-quiz-result]');
    if(card) card.hidden = true;
    document.documentElement.classList.add('quiz-pending');
  }

  function shuffleQuestions(quiz){
    var list = [].slice.call(quiz.querySelectorAll('.quiz-q'));
    var anchor = quiz.querySelector('[data-quiz-note]') || null;
    for(var i = list.length - 1; i > 0; i--){
      var j = Math.floor(Math.random() * (i + 1));
      var tmp = list[i]; list[i] = list[j]; list[j] = tmp;
    }
    list.forEach(function(q, idx){
      var no = q.querySelector('.quiz-no');
      if(no) no.textContent = String(idx + 1).padStart(2, '0');
      if(anchor) quiz.insertBefore(q, anchor); else quiz.appendChild(q);
    });
  }

  addEventListener('pageshow', function(e){ if(e.persisted) location.reload(); });

  function quizStoreKey(){ return 'mdk-quiz:' + location.pathname; }
  function readAttempts(name){
    try { var raw = localStorage.getItem(quizStoreKey() + ':' + encodeURIComponent(name)); return raw ? JSON.parse(raw) : null; }
    catch(e){ return null; }
  }
  function writeAttempts(name, data){
    try { localStorage.setItem(quizStoreKey() + ':' + encodeURIComponent(name), JSON.stringify(data)); } catch(e){}
  }
  function shuffleOptions(quiz){
    quiz.querySelectorAll('.quiz-q .opts').forEach(function(box){
      var list = [].slice.call(box.children);
      for(var i = list.length - 1; i > 0; i--){
        var j = Math.floor(Math.random() * (i + 1));
        var tmp = list[i]; list[i] = list[j]; list[j] = tmp;
      }
      list.forEach(function(o){ box.appendChild(o); });
    });
  }

  document.querySelectorAll('[data-quiz]').forEach(function(quiz){
    resetQuiz(quiz);
    shuffleQuestions(quiz);
    shuffleOptions(quiz);
    var qs = [].slice.call(quiz.querySelectorAll('.quiz-q'));
    if(!qs.length) return;
    var last = qs.length - 1;
    var nameInput = quiz.querySelector('[data-quiz-name]');
    var whoNote = quiz.querySelector('[data-who-note]');
    var attemptsLabel = quiz.querySelector('[data-quiz-attempts]');
    var right = 0, submitted = false, blocked = false, firstAt = null, lastAt = null;
    function mark(){ var now = performance.now(); if(firstAt === null) firstAt = now; lastAt = now; }
    qs.forEach(function(q, i){
      var b = q.querySelector('[data-answer]');
      if(b) b.textContent = i === last ? 'Завершить тест' : 'Ответить';
      q.hidden = i > 0;
    });

    function updateAttempts(){
      if(!nameInput) return false;
      var name = norm(nameInput.value);
      if(!name){
        blocked = false;
        if(attemptsLabel){ attemptsLabel.textContent = 'две попытки на лекцию'; attemptsLabel.classList.remove('limit'); }
        return false;
      }
      var data = readAttempts(name);
      var count = data && data.count ? data.count : 0;
      blocked = count >= 2;
      if(attemptsLabel){
        attemptsLabel.textContent = 'Попыток: ' + count + ' из 2' + (data && data.best != null ? ' · лучший ' + data.best + ' из ' + qs.length : '');
        attemptsLabel.classList.toggle('limit', blocked);
      }
      if(whoNote){
        whoNote.hidden = !blocked;
        whoNote.textContent = blocked ? 'Для этого ФИО попытки закончились: 2 из 2.' : '';
      }
      qs.forEach(function(q){
        var b = q.querySelector('[data-answer]');
        if(b && !submitted) b.disabled = blocked;
      });
      return blocked;
    }
    if(nameInput){
      nameInput.addEventListener('input', updateAttempts);
      nameInput.addEventListener('change', updateAttempts);
    }

    qs.forEach(function(q, idx){
      q.addEventListener('input', function(e){ if(e.target.matches('input')){ mark(); q.classList.remove('missing'); } });
      q.addEventListener('change', function(e){ if(e.target.matches('input')){ mark(); paintPicked(q); q.classList.remove('missing'); } });
      var short = q.querySelector('.short-answer');
      if(short) short.addEventListener('keydown', function(e){ if(e.key === 'Enter'){ e.preventDefault(); mark(); } });
      var answerBtn = q.querySelector('[data-answer]');
      if(answerBtn) answerBtn.addEventListener('click', function(){ answer(q, idx); });
    });

    function answer(q, idx){
      if(submitted) return;
      if(nameInput && !norm(nameInput.value)){
        if(whoNote){ whoNote.hidden = false; whoNote.textContent = 'Укажите ФИО перед началом теста.'; }
        nameInput.focus();
        return;
      }
      if(whoNote) whoNote.hidden = true;
      if(updateAttempts()){
        if(whoNote){ whoNote.hidden = false; whoNote.textContent = 'Для этого ФИО попытки закончились: 2 из 2.'; }
        return;
      }
      var note = q.querySelector('[data-note]');
      if(!hasAnswer(q)){
        if(note){ note.hidden = false; note.textContent = q.dataset.type === 'short' ? 'Введите ответ.' : 'Выберите вариант.'; }
        return;
      }
      if(note) note.hidden = true;
      mark();
      var btn = q.querySelector('[data-answer]');
      if(btn){ btn.disabled = true; btn.hidden = true; }
      if(idx === last){ finish(); }
      else { qs[idx + 1].hidden = false; if(window.__readProgress) window.__readProgress(); }
    }

    function finish(){
      if(submitted) return;
      var note = quiz.querySelector('[data-quiz-note]');
      var missing = qs.filter(function(q){ return !hasAnswer(q); });
      if(missing.length){
        qs.forEach(function(q){ q.classList.toggle('missing', !hasAnswer(q)); });
        if(note){ note.hidden = false; note.textContent = 'Без ответа осталось вопросов: ' + missing.length + '. Ответьте на все и завершите тест снова.'; }
        missing[0].scrollIntoView({block:'center', behavior:'smooth'});
        return;
      }
      submitted = true;
      if(note) note.hidden = true;
      mark();
      var wrong = [];
      qs.forEach(function(q, i){
        q.classList.remove('missing');
        var ok = questionCorrect(q);
        q.classList.add(ok ? 'ok' : 'bad');
        paintPicked(q);
        lock(q);
        var btn = q.querySelector('[data-answer]'); if(btn) btn.hidden = true;
        if(ok) right++; else wrong.push(i + 1);
      });
      var name = nameInput ? nameInput.value.trim() : '';
      var nameKey = norm(name);
      if(nameKey){
        var data = readAttempts(nameKey) || {count: 0, best: 0};
        data.count = (data.count || 0) + 1;
        data.best = Math.max(data.best || 0, right);
        writeAttempts(nameKey, data);
      }
      updateAttempts();
      var card = quiz.querySelector('[data-quiz-result]');
      if(!card) return;
      var total = qs.length, pct = total ? Math.round(right / total * 100) : 0;
      var testMs = (firstAt !== null && lastAt !== null) ? Math.max(0, lastAt - firstAt) : 0;
      card.querySelector('[data-student-name]').textContent = name || 'не указано';
      card.querySelector('[data-modal-result]').textContent = 'Правильных ответов: ' + right + ' из ' + total + ' (' + pct + '%)';
      card.querySelector('[data-modal-wrong]').textContent = wrong.length
        ? 'Вопросы с ошибками: ' + wrong.join(', ') + '. Повторите эти разделы лекции.'
        : 'Ошибок нет.';
      card.querySelector('[data-test-time]').textContent = fmt(testMs);
      card.querySelector('[data-view-time]').textContent = fmt(viewingMs());
      card.hidden = false;
      document.documentElement.classList.remove('quiz-pending');
      if(window.__readProgress) window.__readProgress();
      window.dispatchEvent(new Event('resize'));
    }
  });

  document.querySelectorAll('[data-quiz-guard]').forEach(function(quiz){
    ['copy', 'cut', 'contextmenu', 'dragstart', 'selectstart'].forEach(function(type){
      quiz.addEventListener(type, function(e){
        if(e.target && e.target.closest && e.target.closest('input, textarea')) return;
        e.preventDefault();
      });
    });
  });
})();
"""

def shuffled_options(opts: list, correct: list, seed_text: str) -> list:
    """Deterministic seeded order of answer options for any choice question.

    The source usually lists the correct options together at the top, so the
    page would give them away. Shuffle with a stable seed and reject orders
    that still reveal the pattern: a leading run of all correct options, or
    three or more correct options in a row.
    """
    n = len(opts)
    if n < 2:
        return list(range(n))
    indices = list(range(n))
    good = set(correct)
    if len(good) == n:
        return indices  # everything is correct, order hides nothing
    rng = random.Random(sum((i + 1) * ord(ch) for i, ch in enumerate(seed_text)))
    for _ in range(200):
        rng.shuffle(indices)
        pos = [i for i, oi in enumerate(indices) if oi in good]
        if pos == list(range(len(pos))):  # a leading run of all correct options
            continue
        if any(c - b == 1 and b - a == 1 for a, b, c in zip(pos, pos[1:], pos[2:])):
            continue  # three or more correct options in a row
        return indices
    return indices


def shuffled_questions(questions: list) -> list:
    """Deterministic order that mixes single, multiple and short-answer questions.

    The source usually groups all single-choice questions first, then all
    multiple-choice and finally all short answers, so the test telegraphs its
    shape. Spread every type evenly through the test with a stable seed, then
    swap neighbours to avoid three questions of the same type in a row where a
    different type is still available.
    """
    if len(questions) < 3:
        return list(questions)

    def kind(q):
        if q["short"]:
            return "short"
        return "multi" if len(q["correct"]) > 1 else "single"

    groups = {}
    for q in questions:
        groups.setdefault(kind(q), []).append(q)
    if len(groups) < 2:
        return list(questions)
    seed = sum((i + 1) * ord(ch) for i, q in enumerate(questions) for ch in q["q"])
    rng = random.Random(seed)
    for group in groups.values():
        rng.shuffle(group)
    scored = []
    for group in groups.values():
        for i, q in enumerate(group):
            scored.append(((i + 0.5) / len(group), rng.random(), q))
    scored.sort(key=lambda item: (item[0], item[1]))
    order = [q for _, _, q in scored]
    kinds = [kind(q) for q in order]
    for i in range(2, len(order)):
        if kinds[i] == kinds[i - 1] == kinds[i - 2]:
            for j in range(i + 1, len(order)):
                if kinds[j] != kinds[i]:
                    order[i], order[j] = order[j], order[i]
                    kinds[i], kinds[j] = kinds[j], kinds[i]
                    break
    return order


def render_quiz(block: list, n: int, kind: str = "chapter", guard: bool = False,
                subject_label: str = "") -> tuple:
    """Parse Q: / + / - / = lines into an interactive, self-scoring test.

    A question with one `+` is single-choice, several `+` lines make it
    multiple-choice, and `=` lines make a short answer. Every lecture should
    have 15 questions covering all three types.
    """
    questions, cur = [], None
    for raw in block:
        t = raw.strip()
        if not t:
            continue
        if t.startswith("Q:"):
            cur = {"q": t[2:].strip(), "opts": [], "correct": [], "why": "", "short": []}
            questions.append(cur)
        elif t.startswith("!") and cur is not None:
            cur["why"] = t[1:].strip()
        elif t.startswith("=") and cur is not None:
            cur["short"].append(t[1:].strip())
        elif t.startswith("+") and cur is not None:
            cur["correct"].append(len(cur["opts"]))
            cur["opts"].append(t[1:].strip())
        elif t.startswith("-") and cur is not None:
            cur["opts"].append(t[1:].strip())
    if not questions:
        return "", False
    questions = shuffled_questions(questions)
    items = []
    for qi, q in enumerate(questions):
        is_short = bool(q["short"])
        is_multi = not is_short and len(q["correct"]) > 1
        if is_short and q["opts"]:
            print(f"WARNING: quiz question {qi + 1} mixes options and short answers; using short answer")
        if not is_short and not q["correct"]:
            print(f"WARNING: quiz question {qi + 1} has no correct option")
        why = (f'<p class="quiz-why" hidden>{md(q["why"])[3:-4]}</p>' if q.get("why") else "")
        hidden = "" if qi == 0 else " hidden"
        number = f'<span class="quiz-no" aria-hidden="true">{qi + 1:02d}</span>'
        actions = ('<div class="quiz-actions"><button type="button" class="quiz-answer" data-answer>Ответить</button>'
                   '<span class="quiz-note" data-note hidden></span></div>')
        if is_short:
            answers = esc(json.dumps(q["short"], ensure_ascii=False))
            body = (f'<input type="text" class="short-answer" data-answers="{answers}" '
                    f'placeholder="Введите ответ" autocomplete="off" spellcheck="false" '
                    f'aria-label="{esc(q["q"])}">')
            items.append(f'<div class="quiz-q" data-type="short" data-q="{qi + 1}"{hidden}>'
                         f'<p class="quiz-p">{number}{md(q["q"])[3:-4]}</p>'
                         f'{body}{why}{actions}</div>')
        else:
            input_type = "checkbox" if is_multi else "radio"
            order = shuffled_options(q["opts"], q["correct"], q["q"])
            opts = "".join(
                f'<label class="opt"><input type="{input_type}" name="q{n}_{qi}" value="{oi}" autocomplete="off"'
                f'{" data-ok" if oi in q["correct"] else ""}><span>{md(q["opts"][oi])[3:-4]}</span></label>'
                for oi in order)
            qtype = "multi" if is_multi else "single"
            items.append(f'<div class="quiz-q" data-type="{qtype}" data-correct="{len(q["correct"])}" data-q="{qi + 1}"{hidden}>'
                         f'<p class="quiz-p">{number}{md(q["q"])[3:-4]}</p><div class="opts">{opts}</div>{why}{actions}</div>')
    if kind == "chapter":
        counts = {"single": 0, "multi": 0, "short": 0}
        for q in questions:
            if q["short"]:
                counts["short"] += 1
            elif len(q["correct"]) > 1:
                counts["multi"] += 1
            else:
                counts["single"] += 1
        if len(questions) != 15:
            print(f"WARNING: lecture quiz has {len(questions)} questions, expected 15")
        if not all(counts.values()):
            print("WARNING: lecture quiz must contain single-choice, multiple-choice and short-answer questions")
    submit_box = ('<p class="quiz-note quiz-submit-note" data-quiz-note hidden></p>')
    who = ('<div class="quiz-who">'
           '<label class="quiz-who-label"><span>ФИО</span>'
           '<input type="text" class="quiz-name" data-quiz-name maxlength="80" autocomplete="off" '
           'placeholder="Иванов Иван Иванович"></label>'
           '<span class="quiz-attempts" data-quiz-attempts>две попытки на лекцию</span>'
           '<span class="quiz-note" data-who-note hidden></span></div>')
    result = ('<div class="quiz-result" data-quiz-result hidden aria-live="polite">'
              '<span class="label">Результат теста</span><h3>Тест завершён</h3>'
              + (f'<p class="modal-subject">{esc(subject_label)}</p>' if subject_label else "")
              + '<p class="modal-name-line">ФИО: <b data-student-name></b></p>'
              '<p class="modal-result" data-modal-result></p>'
              '<p class="modal-result" data-modal-wrong></p>'
              '<dl class="modal-times">'
              '<div><dt>Время выполнения теста</dt><dd data-test-time>00:00</dd></div>'
              '<div><dt>Время просмотра лекции</dt><dd data-view-time>00:00</dd></div>'
              '</dl></div>')
    guard_attr = " data-quiz-guard" if guard else ""
    html_block = (f'\n<div class="quiz" data-quiz{guard_attr}>'
                  f'{who}{"".join(items)}{submit_box}{result}</div>\n')
    return html_block, True


def preprocess(body: str, base: Path, figures: list, page_kind: str = "chapter", guard: bool = False,
               quiz_subject: str = ""):
    """Turn callouts, figures, gates and quizzes into HTML blocks before Markdown runs."""
    out, lines, i, n_fig = [], body.split("\n"), 0, len(figures)
    n_vid = 0
    has_quiz = False
    has_gate = False
    in_fence = False
    while i < len(lines):
        line = lines[i]
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        if in_fence:
            out.append(line); i += 1; continue
        gm = re.match(r"^::gate\s+(.+?)\s*$", line.strip())
        if gm:
            question = md(gm.group(1).strip())[3:-4]
            block, i = [], i + 1
            fence = False
            closed = False
            while i < len(lines):
                candidate = lines[i]
                if candidate.lstrip().startswith("```"):
                    fence = not fence
                if not fence and candidate.strip() == "::/gate":
                    closed = True
                    i += 1
                    break
                block.append(candidate)
                i += 1
            if not closed:
                print("WARNING: ::gate was not closed with ::/gate; closing it at the end")
            inner_pre, inner_quiz, inner_gate = preprocess("\n".join(block), base, figures, page_kind, guard, quiz_subject)
            if inner_gate:
                print("WARNING: nested gates are not supported; flatten the lecture gates")
            inner_html = md(inner_pre)
            n_fig = len(figures)
            has_quiz = has_quiz or inner_quiz
            out.extend(["", '<div class="gate-step" data-gate>',
                        '<p class="gate-action"><button type="button" class="gate-btn" aria-expanded="false">'
                        '<span class="gate-q" aria-hidden="true">?</span>'
                        f'<span>{question}</span></button></p>',
                        f'<div class="gate-content" hidden>{inner_html}</div>',
                        '</div>', ""])
            has_gate = True
            continue
        if line.strip() == "::quiz":
            block = []
            i += 1
            while i < len(lines):
                t = lines[i].strip()
                if t.startswith("::"):
                    break
                if not t:
                    # a blank line belongs to the block only if a quiz line follows it
                    j = i + 1
                    while j < len(lines) and not lines[j].strip():
                        j += 1
                    nxt = lines[j].strip() if j < len(lines) else ""
                    if nxt.startswith(("Q:", "+", "-", "!", "=")):
                        block.append(""); i += 1; continue
                    break
                block.append(lines[i]); i += 1
            qhtml, found = render_quiz(block, i, page_kind, guard, quiz_subject)
            has_quiz = has_quiz or found
            out.append("")
            out.append(qhtml)
            out.append("")
            continue
        fm = re.match(r"^::figure\s+([\w\-]+)\s*(?:\|\s*(.*))?$", line.strip())
        if fm:
            n_fig += 1
            out.append("")
            out.append(figure_html(fm.group(1), (fm.group(2) or "").strip(), n_fig, base, figures))
            out.append("")
            i += 1
            continue
        vm = re.match(r"^::video\s+([^\s|]+)\s*(?:\|\s*(.*))?$", line.strip())
        if vm:
            n_vid += 1
            out.append("")
            out.append(video_html(vm.group(1), (vm.group(2) or "").strip(), base, n_vid))
            out.append("")
            i += 1
            continue
        cm = re.match(r"^>\s*\[!(\w+)\]\s*(.*)$", line)
        if cm:
            callout_kind, title = cm.group(1).upper(), cm.group(2).strip()
            block = []
            i += 1
            while i < len(lines) and lines[i].startswith(">"):
                block.append(re.sub(r"^>\s?", "", lines[i]))
                i += 1
            inner = md("\n".join(block))
            if callout_kind == "CHECK":
                q = md(title)[3:-4] if title else "Проверьте себя"
                out.append(f'\n<details class="check"><summary><span>{q}</span></summary><div>{inner}</div></details>\n')
            elif callout_kind == "RECAP":
                out.append(f'\n<div class="recap"><span class="label">{esc(title or "Итоги занятия")}</span>{inner}</div>\n')
            else:
                label = title or CALLOUT_LABELS.get(callout_kind, callout_kind.title())
                out.append(f'\n<div class="callout {callout_kind.lower()}"><span class="label">{esc(label)}</span>{inner}</div>\n')
            continue
        out.append(line)
        i += 1
    return "\n".join(out), has_quiz, has_gate


def checklist_block(items: list) -> str:
    rows = []
    for i, item in enumerate(items, 1):
        label = re.sub(r"[;.,]\s*$", "", item.strip())
        if label and not label.startswith("<") and label[0].islower():
            label = label[0].upper() + label[1:]
        rows.append(
            f'<tr><td>{label}</td>'
            f'<td><input type="checkbox" class="check-done" aria-label="Пункт {i} сделан"></td>'
            f'<td><input type="checkbox" class="check-left" aria-label="Пункт {i} остался"></td></tr>'
        )
    return (
        "<h2>Чек-лист выполнения работы</h2>\n"
        "<p>Отметьте, что уже сделано, а что осталось. Незакрытые пункты показывают, что ещё нужно выполнить.</p>\n"
        '<table class="work-checklist"><thead><tr><th>Что сдать</th><th>Сделано</th><th>Осталось</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table>\n'
    )


def insert_work_checklist(html_body: str) -> str:
    """Add a practical work checklist before the assessment criteria."""
    if "work-checklist" in html_body:
        return html_body
    marker = "<h2>Критерии оценки</h2>"
    if marker not in html_body:
        return html_body
    # Some practices already describe the checklist as a plain table. Replace it
    # with the interactive one instead of adding a second block.
    existing = re.search(
        r"<h2[^>]*>\s*Чек-лист выполнения(?:\s+работы)?\s*</h2>\s*<table[^>]*>.*?</table>",
        html_body,
        re.S,
    )
    if existing:
        table = re.search(r"<table[^>]*>.*?</table>", existing.group(0), re.S).group(0)
        items = []
        for row in re.findall(r"<tr[^>]*>(.*?)</tr>", table, re.S):
            if "<th" in row:
                continue
            cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
            if cells and cells[0].strip():
                items.append(cells[0].strip())
        if items:
            return html_body.replace(existing.group(0), checklist_block(items), 1)
    items = []
    match = re.search(r"<h2[^>]*>\s*Что сдать\s*</h2>\s*(<ol[^>]*>.*?</ol>|<ul[^>]*>.*?</ul>)", html_body, re.S)
    if match:
        items = re.findall(r"<li>(.*?)</li>", match.group(1), re.S)
    if not items:
        # Some practices describe the deliverable in a paragraph instead of a list.
        section = re.search(r"<h2[^>]*>\s*Что сдать\s*</h2>(.*?)(?=<h2)", html_body, re.S)
        if section:
            for para in re.findall(r"<p>(.*?)</p>", section.group(1), re.S):
                text = re.sub(r"<[^>]+>", "", para).strip()
                for sentence in re.split(r"(?<=[.!?])\s+(?=[А-ЯЁA-Z])", text):
                    sentence = sentence.strip()
                    if len(sentence.split()) >= 3:
                        items.append(sentence)
    if not items:
        items = ["Комплект файлов подготовлен", "Проверки выполнены", "Отчёт оформлен"]
    return html_body.replace(marker, checklist_block(items) + marker, 1)


def number_headings(html_body: str):
    toc, n = [], 0
    seen = set()

    def rep(m):
        nonlocal n
        attrs, text = m.group(1) or "", m.group(2)
        if 'class="nonum"' in attrs:
            return m.group(0)
        n += 1
        without_num = re.sub(r'<span class="num">.*?</span>', "", text)
        plain = html.unescape(re.sub(r"<[^>]+>", "", without_num))
        idm = re.search(r'id="([^"]+)"', attrs)
        if idm:
            hid = idm.group(1)
        else:
            hid = re.sub(r"[^\w]+", "-", plain.lower(), flags=re.UNICODE).strip("-") or "section"
            base, k = hid, 2
            while hid in seen:
                hid, k = f"{base}-{k}", k + 1
        seen.add(hid)
        toc.append((hid, plain))
        return f'<h2 id="{hid}"><span class="num">{n:02d}</span>{text}</h2>'

    return re.sub(r"<h2([^>]*)>(.*?)</h2>", rep, html_body), toc


def lesson_label(cj, dirname: str):
    """Number(s) of the занятие this chapter occupies, e.g. "1" or "11-12".

    A lesson of 180 minutes takes two pair-slots, so it spans two consecutive numbers.
    """
    if not cj:
        return None
    try:
        chapters = json.loads(cj.read_text(encoding="utf-8")).get("chapters", [])
    except Exception:
        return None
    start = 1
    for ch in chapters:
        if ch.get("pinned"):
            continue
        d = ch.get("dir") or f'{int(ch["n"]):02d}-{ch.get("slug", "")}'
        pairs = max(1, round(int(ch.get("minutes") or 90) / 90))
        lo, hi = start, start + pairs - 1
        if d == dirname:
            return f"{lo}" if lo == hi else f"{lo}-{hi}"
        start += pairs
    return None


def fence_languages(source: str) -> list:
    """Languages of fenced code blocks in source order (empty fence means text)."""
    langs, inside = [], False
    for line in source.splitlines():
        match = re.match(r"^\s*```([^\s`]*)", line)
        if not match:
            continue
        if inside:
            inside = False
        else:
            langs.append(match.group(1) or "text")
            inside = True
    return langs


CODE_LANG_ALIASES = {
    "py": "python", "js": "javascript", "ts": "typescript",
    "sh": "bash", "shell": "bash", "ps1": "powershell", "ps": "powershell",
    "yml": "yaml", "htm": "html",
}


def label_code_blocks(source: str, html: str) -> str:
    """Add the fence language to every highlighted block as data-lang."""
    langs = fence_languages(source)
    index = 0

    def repl(match):
        nonlocal index
        lang = langs[index] if index < len(langs) else "text"
        index += 1
        lang = CODE_LANG_ALIASES.get(lang.lower(), lang.lower() or "text")
        return f'<div class="codehilite" data-lang="{esc(lang)}">'

    return re.sub(r'<div class="codehilite">', repl, html)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src_path = Path(sys.argv[1]).resolve()
    base = src_path.parent
    src = src_path.read_text(encoding="utf-8")
    fm, body = split_front(src)
    bad = dash_lines(src)
    for fdir in sorted((base / "figures").glob("*/")):
        b = fdir / "brief.md"
        if b.exists() and dash_lines(b.read_text(encoding="utf-8")):
            print(f"WARNING: em dash in {b.relative_to(base)} (card text must not have any)")

    cj = find_course_json(base)
    course = load_course(cj) if cj else dict(FALLBACK, title=fm.get("course", ""), code=fm.get("glyph", ""))
    if cj and len(sys.argv) < 3:
        out = cj.parent / "dist" / f"{base.name}.html"
    else:
        out = Path(sys.argv[2]) if len(sys.argv) > 2 else base / f"{src_path.stem}.html"
    out.parent.mkdir(parents=True, exist_ok=True)

    figures = []
    kind = fm.get("kind", "chapter")  # chapter | notes | cheatsheet
    quiz_subject = " ".join(
        str(x).strip() for x in (course.get("code"), fm.get("chapter")) if str(x or "").strip()
    )
    pre, has_quiz, has_gate = preprocess(body, base, figures, kind, bool(fm.get("quiz_guard", True)), quiz_subject)
    raw_html = insert_work_checklist(md(pre))
    html_body, toc = number_headings(raw_html)
    html_body = label_code_blocks(pre, html_body)

    ch = fm.get("chapter")
    cards = is_cards(course)
    label = None if cards else lesson_label(cj, base.name)
    pills = []
    if cards:
        pills.append(f'<span class="pill dark">{esc(ch or "Раздел")}</span>')
    elif label:
        word = "Занятие" if "-" not in label else "Занятия"
        pills.append(f'<span class="pill dark">{word} {label}</span>')
    elif ch is not None:
        pills.append(f'<span class="pill dark">{esc(ch)}</span>')
    elif kind != "chapter":
        pills.append(f'<span class="pill dark">{esc(kind)}</span>')
    if course.get("title"):
        pills.append(f'<span class="pill">{esc(course["title"])}</span>')
    glyph = fm.get("glyph") or course.get("code", "")
    accent = course.get("accent", FALLBACK["accent"])
    seed = (sum(ord(ch) for ch in course.get("slug", base.name)) % 97) / 97.0
    hero = f"""<header class="hero hero-lesson" data-shader data-accent="{esc(accent)}" data-seed="{seed:.3f}">
<canvas class="shader-bg" width="820" height="300" aria-hidden="true" style="background:linear-gradient(135deg,#08090D,{esc(accent)} 58%,#08090D)"></canvas>
<div class="badges">{''.join(pills)}</div>
<div class="hero-panel"><h1>{esc(fm.get('title', src_path.stem))}</h1><p class="dek">{esc(fm.get('dek', ''))}</p></div>
<div class="glyph" aria-hidden="true">{esc(glyph)}</div></header>"""

    outcomes = ""
    if fm.get("outcomes"):
        outcomes_title = "Что вы разберёте в этом разделе" if cards else "После этого занятия вы сможете"
        outcomes = f'<section class="outcomes"><b>{outcomes_title}</b><ul>' + "".join(
            f"<li>{md(str(o))[3:-4]}</li>" for o in fm["outcomes"]) + "</ul></section>"
    toc_title = "Содержание раздела" if cards else "Содержание занятия"
    toc_free = not bool(fm.get("toc_lock", True))
    toc_icons = bool(fm.get("toc_icons", False))
    has_toc = len(toc) >= 2
    sidebar = ""
    backdrop = ""
    if has_toc:
        toc_links = []
        icon = '<span class="toc-ico" aria-hidden="true"></span>' if toc_icons else ""
        for i, (h, t) in enumerate(toc):
            if i == 0:
                toc_links.append(f'<li><a href="#{h}" class="is-active">{icon}{esc(t)}</a></li>')
            elif toc_free:
                toc_links.append(f'<li><a href="#{h}">{icon}{esc(t)}</a></li>')
            else:
                toc_links.append(
                    f'<li><a href="#{h}" class="is-locked" aria-disabled="true" '
                    f'tabindex="-1">{icon}{esc(t)}</a></li>'
                )
        nav_cls = "side-toc" + (" toc-icons" if toc_icons else "")
        free_attr = ' data-free="true"' if toc_free else ""
        sidebar = (
            '<aside class="lesson-sidebar" id="lessonToc" aria-label="Содержание занятия">'
            f'<div class="lesson-sidebar-head"><span>{toc_title}</span></div>'
            f'<nav class="{nav_cls}"{free_attr}><ol>' + "".join(toc_links)
            + '</ol></nav>' + READ_PROGRESS_HTML + '</aside>'
        )
        backdrop = '<div class="toc-backdrop" aria-hidden="true"></div>'

    pager = ""
    back_href = ""
    if cj:
        all_chapters = json.loads(cj.read_text(encoding="utf-8")).get("chapters", [])
        availability = load_availability(cj.parent)
        # every written chapter gets a pager slot, so a closed next lesson can show as unavailable
        chapters = [
            c
            for c in all_chapters
            if (cj.parent / "chapters" / (c.get("dir") or f'{int(c["n"]):02d}-{c["slug"]}')).joinpath("chapter.md").exists()
        ]
        slugs = [c.get("dir") or f'{int(c["n"]):02d}-{c["slug"]}' for c in chapters]
        if base.name in slugs:
            k = slugs.index(base.name)
            prev_ = chapters[k - 1] if k > 0 else None
            next_ = chapters[k + 1] if k + 1 < len(chapters) else None

            # the rail's back arrow returns to the discipline plan
            back_href = "index.html" if cj else ""

            def pager_item(c, s, lab, cls=""):
                if not c:
                    return "<span></span>"
                if is_open(course, s, availability):
                    return f'<a class="{cls}" href="{s}.html"><span>{lab}</span>{esc(c["title"])}</a>'
                return f'<span class="pager-off {cls}" aria-disabled="true"><span>{lab}</span>Пока недоступно</span>'

            prev_label = "← Предыдущий раздел" if cards else "← Предыдущее занятие"
            next_label = "Следующий раздел →" if cards else "Следующее занятие →"
            pager = (f'<nav class="pager">{pager_item(prev_, slugs[k-1] if prev_ else "", prev_label)}'
                     f'{pager_item(next_, slugs[k+1] if next_ else "", next_label, "next")}</nav>')
            pager = pager.replace('class="next"', 'class="next" style="text-align:right;margin-left:auto"')

    dark_fmt = HtmlFormatter(style="github-dark")
    code_css = (HtmlFormatter(style="default").get_style_defs(".codehilite")
                + "\n" + dark_fmt.get_style_defs(":root[data-theme=dark] .codehilite")
                + "\n@media (prefers-color-scheme: dark){\n"
                + dark_fmt.get_style_defs(":root:not([data-theme=light]) .codehilite") + "\n}"
                + "\n.codehilite,.codehilite pre{background:var(--code-bg)!important}")

    fig_script = FIG_SCRIPT.replace("__FIX__", json.dumps(IFRAME_FIX).replace("</", "<\\/"))
    script = (SHADER_JS + (GATE_SCRIPT if has_gate else "") + READ_SCRIPT + REVEAL_SCRIPT + RECAP_SCRIPT
              + PDF_SCRIPT + CHECKLIST_SCRIPT
              + (fig_script if any(f["status"] == "built" for f in figures) else "")
              + (QUIZ_SCRIPT if has_quiz else ""))
    modals = QUIZ_MODALS_HTML if has_quiz else ""
    gate_noscript = GATE_NOSCRIPT if has_gate else ""
    quiz_noscript = QUIZ_NOSCRIPT if has_quiz else ""
    if cj:
        home_href, year_href, course_href = "../../index.html", "../index.html", "index.html"
    else:
        home_href, year_href, course_href = "index.html", "index.html", "index.html"
    top = topbar("lesson", home=home_href, year=year_href, course=course_href, pdf=True, toc=has_toc)
    layout_cls = "lesson-layout" if has_toc else "lesson-layout no-toc"
    if "recap-figure" in html_body:
        layout_cls += " has-recap"
    body_html = (f'{top}{backdrop}<div class="lesson-frame" aria-hidden="true"></div>'
                 f'<div class="{layout_cls}">{sidebar}'
                 f'<main class="page lesson-page">{hero}{outcomes}'
                 f'<article class="prose">{html_body}</article>{pager}</main></div>'
                 f'{modals}{gate_noscript}{quiz_noscript}')
    out.write_text(page(fm.get("title", "Занятие"), body_html, accent_vars(course), code_css,
                        script), encoding="utf-8")
    if bad:
        print(f"WARNING: em dash in {src_path.name} on line(s) {', '.join(map(str, bad))}: rewrite with a comma, colon, parentheses or a new sentence")
    built = sum(f["status"] == "built" for f in figures)
    pending = [f["id"] for f in figures if f["status"] == "pending"]
    print(f"wrote {out}: {len(toc)} sections, {built} figures embedded"
          + (f", pending: {', '.join(pending)}" if pending else ""))


if __name__ == "__main__":
    main()
