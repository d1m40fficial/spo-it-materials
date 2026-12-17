#!/usr/bin/env python3
"""Validate an exam bank and build exam.html for a discipline.

Usage:
    python tools/ks/scripts/build_exam.py courses/<year>/<code>/exam.json
    python tools/ks/scripts/build_exam.py courses/<year>/<code>/exam.json --check

The bank contains 30 questions; every page load picks 20 at random and shuffles
questions and options. Correct answers and explanations are embedded encoded
and are never shown in the visible page text.
"""
import argparse
import base64
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from _pages import accent_vars, esc, load_course, page, topbar  # noqa: E402

DASH_RE = re.compile(r"[\u2014\u2015]")
BANK_SIZE = 30
DEFAULT_PICK = 20


def _texts(q: dict) -> list:
    out = [str(q.get("q", "")), str(q.get("why", ""))]
    out += [str(x) for x in (q.get("options") or [])]
    out += [str(x) for x in (q.get("answers") or [])]
    return out


def _norm_text(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "").strip().casefold())


def validate_exam(data: dict) -> list:
    """Return a list of human-readable problems; an empty list means the bank is valid."""
    errors = []
    if not isinstance(data, dict):
        return ["exam.json must contain a JSON object"]
    pick = data.get("pick", DEFAULT_PICK)
    if not isinstance(pick, int) or pick != DEFAULT_PICK:
        errors.append(f'pick must be {DEFAULT_PICK}, got {pick!r}')
    if not str(data.get("title", "")).strip():
        errors.append("title is required")
    questions = data.get("questions")
    if not isinstance(questions, list):
        return errors + ["questions must be a list"]
    if len(questions) != BANK_SIZE:
        errors.append(f"bank must contain {BANK_SIZE} questions, got {len(questions)}")
    seen = set()
    for i, q in enumerate(questions, 1):
        tag = f"question {i}"
        if not isinstance(q, dict):
            errors.append(f"{tag}: must be an object")
            continue
        qtype = q.get("type")
        if qtype not in ("single", "multi", "short"):
            errors.append(f"{tag}: type must be single, multi or short, got {qtype!r}")
            continue
        text = str(q.get("q", "")).strip()
        if not text:
            errors.append(f"{tag}: question text is empty")
        key = _norm_text(text)
        if key:
            if key in seen:
                errors.append(f"{tag}: duplicate question text")
            seen.add(key)
        if not str(q.get("why", "")).strip():
            errors.append(f"{tag}: why (author explanation) is required")
        for value in _texts(q):
            if DASH_RE.search(value):
                errors.append(f"{tag}: em dash is not allowed in question text")
                break
        if qtype in ("single", "multi"):
            options = q.get("options")
            if not isinstance(options, list) or len(options) != 4:
                errors.append(f"{tag}: {qtype} needs exactly 4 options")
                options = options if isinstance(options, list) else []
            for oi, opt in enumerate(options, 1):
                if not str(opt).strip():
                    errors.append(f"{tag}: option {oi} is empty")
            if len({_norm_text(o) for o in options}) != len(options):
                errors.append(f"{tag}: duplicate options")
            correct = q.get("correct")
            if not isinstance(correct, list) or not correct:
                errors.append(f"{tag}: correct must be a non-empty list of option indexes")
                continue
            if any(not isinstance(c, int) or c < 0 or c >= len(options) for c in correct):
                errors.append(f"{tag}: correct index is out of range")
                continue
            if len(set(correct)) != len(correct):
                errors.append(f"{tag}: correct indexes repeat")
            if qtype == "single" and len(correct) != 1:
                errors.append(f"{tag}: single needs one correct option, got {len(correct)}")
            if qtype == "multi" and not (2 <= len(correct) <= 3):
                errors.append(f"{tag}: multi needs 2 or 3 correct options, got {len(correct)}")
        else:
            answers = q.get("answers")
            if not isinstance(answers, list) or not answers:
                errors.append(f"{tag}: short needs a non-empty answers list")
            else:
                if len(answers) > 3:
                    errors.append(f"{tag}: short allows at most 3 answers")
                for ai, ans in enumerate(answers, 1):
                    if not str(ans).strip():
                        errors.append(f"{tag}: answer {ai} is empty")
    counts = {"single": 0, "multi": 0, "short": 0}
    for q in questions:
        if isinstance(q, dict) and q.get("type") in counts:
            counts[q["type"]] += 1
    if len(questions) == BANK_SIZE and not all(counts.values()):
        errors.append(
            "bank must contain all three types: "
            f"single={counts['single']}, multi={counts['multi']}, short={counts['short']}"
        )
    return errors


EXAM_CSS = r"""
.exam-page{max-width:880px}
.exam-lead{margin:0 0 18px;padding:18px 22px;border:1px solid var(--rule);border-radius:14px;background:var(--card);color:var(--ink-2);line-height:1.6}
.exam-lead b{color:var(--ink)}
.exam-lead .exam-stats{display:flex;flex-wrap:wrap;gap:10px;margin-top:12px}
.exam-lead .exam-stat{font:600 12px var(--font-mono);color:var(--ink-2);border:1px solid var(--rule);border-radius:999px;padding:7px 12px;background:var(--paper)}
.exam-shell{margin-top:8px}
.exam-shell .quiz-who{padding:14px 16px;border:1px solid var(--rule);border-radius:14px;background:var(--card);margin-bottom:20px}
.exam-shell .quiz-q{border-color:var(--rule);box-shadow:0 1px 3px rgba(0,0,0,.04)}
.exam-shell .quiz-result{margin-top:22px}
.exam-done{opacity:.92}
.exam-rules{margin:0 0 14px;font-size:13.5px;line-height:1.55;color:var(--ink-2)}
@media (max-width:620px){
  .exam-page{padding-left:12px;padding-right:12px}
  .exam-lead{padding:14px 16px}
  .exam-shell .quiz-who{padding:12px}
  .exam-shell .quiz-who-label{flex-wrap:wrap}
  .exam-shell .quiz-who-label input{min-width:0;width:100%}
}
@media print{.exam-shell .quiz-actions,.exam-shell .quiz-who{display:none!important}}
"""

EXAM_SCRIPT_TEMPLATE = r"""
(function(){
  var BANK = JSON.parse(__decode(EXAM_B64)__);
  var QUESTIONS = (BANK && BANK.questions) || [];
  var PICK = BANK && BANK.pick ? BANK.pick : 20;

  function decode(b64){
    var bin = atob(b64);
    var bytes = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    return new TextDecoder('utf-8').decode(bytes);
  }
  function esc(s){
    return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
  }
  function norm(s){ return String(s || '').trim().toLowerCase().replace(/\u0451/g,'\u0435').replace(/\s+/g,' '); }
  function shuffle(list){
    for (var i = list.length - 1; i > 0; i--){
      var j = Math.floor(Math.random() * (i + 1));
      var t = list[i]; list[i] = list[j]; list[j] = t;
    }
    return list;
  }
  function fmt(ms){
    var s = Math.max(0, Math.round(ms / 1000));
    var m = Math.floor(s / 60); s = s % 60;
    return (m < 10 ? '0' : '') + m + ':' + (s < 10 ? '0' : '') + s;
  }

  var picked = shuffle(QUESTIONS.slice()).slice(0, PICK).map(function(q){
    if (q.type === 'short') return {type:'short', q:q.q, answers:(q.answers || []).slice(), why:q.why};
    var order = shuffle(q.options.map(function(_, i){ return i; }));
    var options = order.map(function(i){ return q.options[i]; });
    var correct = (q.correct || []).map(function(i){ return order.indexOf(i); }).sort(function(a,b){ return a - b; });
    return {type:q.type, q:q.q, options:options, correct:correct, why:q.why};
  });

  var host = document.getElementById('examQuestions');
  var nameInput = document.getElementById('examName');
  var attemptsLabel = document.getElementById('examAttempts');
  var whoNote = document.getElementById('examWhoNote');
  var submitNote = document.getElementById('examNote');
  var resultCard = document.getElementById('examResult');
  if (!host || !nameInput) return;

  var last = picked.length - 1;
  picked.forEach(function(q, i){
    var card = document.createElement('div');
    card.className = 'quiz-q';
    card.dataset.type = q.type;
    card.dataset.index = String(i);
    if (i > 0) card.hidden = true;
    var body;
    if (q.type === 'short'){
      body = '<input type="text" class="short-answer" placeholder="Введите ответ" autocomplete="off" spellcheck="false" aria-label="' + esc(q.q) + '">';
    } else {
      var inputType = q.type === 'multi' ? 'checkbox' : 'radio';
      body = '<div class="opts">' + q.options.map(function(opt, oi){
        return '<label class="opt"><input type="' + inputType + '" name="eq' + i + '_' + oi + '" autocomplete="off"><span>' + esc(opt) + '</span></label>';
      }).join('') + '</div>';
    }
    var action = i === last ? 'Завершить экзамен' : 'Ответить';
    card.innerHTML = '<p class="quiz-p"><span class="quiz-no" aria-hidden="true">' + String(i + 1).padStart(2, '0') + '</span>' + esc(q.q) + '</p>' + body
      + '<div class="quiz-actions"><button type="button" class="quiz-answer" data-answer>' + action + '</button><span class="quiz-note" data-note hidden></span></div>';
    host.appendChild(card);
  });
  var qs = Array.prototype.slice.call(host.querySelectorAll('.quiz-q'));
  var right = 0, submitted = false, blocked = false, firstAt = null, lastAt = null, openedAt = performance.now();

  function mark(){ var now = performance.now(); if (firstAt === null) firstAt = now; lastAt = now; }
  function storeKey(name){ return 'mdk-exam:' + location.pathname + ':' + encodeURIComponent(name); }
  function readAttempts(name){
    try { var raw = localStorage.getItem(storeKey(name)); return raw ? JSON.parse(raw) : null; } catch(e){ return null; }
  }
  function writeAttempts(name, data){
    try { localStorage.setItem(storeKey(name), JSON.stringify(data)); } catch(e){}
  }
  function qInputs(q){ return Array.prototype.slice.call(q.querySelectorAll('input')); }
  function lockQuestion(q){ qInputs(q).forEach(function(i){ i.disabled = true; }); }
  function hasAnswer(q){
    if (q.dataset.type === 'short'){
      var input = q.querySelector('.short-answer');
      return !!(input && input.value.trim());
    }
    return q.querySelectorAll('input:checked').length > 0;
  }
  function questionCorrect(q, index){
    var src = picked[index];
    if (src.type === 'short'){
      var input = q.querySelector('.short-answer');
      var value = input ? norm(input.value) : '';
      return !!value && src.answers.some(function(a){ return norm(a) === value; });
    }
    var chosen = Array.prototype.slice.call(q.querySelectorAll('input:checked'));
    if (src.type === 'multi'){
      if (chosen.length !== src.correct.length) return false;
      var chosenIdx = chosen.map(function(i){ return Array.prototype.indexOf.call(i.closest('.opts').querySelectorAll('input'), i); }).sort(function(a,b){ return a - b; });
      return chosenIdx.length === src.correct.length && chosenIdx.every(function(v, k){ return v === src.correct[k]; });
    }
    if (chosen.length !== 1) return false;
    var idx = Array.prototype.indexOf.call(chosen[0].closest('.opts').querySelectorAll('input'), chosen[0]);
    return idx === src.correct[0];
  }

  function updateAttempts(){
    var name = norm(nameInput.value);
    if (!name){
      blocked = false;
      if (attemptsLabel){ attemptsLabel.textContent = 'две попытки на экзамен'; attemptsLabel.classList.remove('limit'); }
      if (whoNote){ whoNote.hidden = true; whoNote.textContent = ''; }
      qs.forEach(function(q){ var b = q.querySelector('[data-answer]'); if (b && !submitted) b.disabled = false; });
      return false;
    }
    var data = readAttempts(name) || {count: 0, best: 0};
    var count = data.count || 0;
    blocked = count >= 2;
    if (attemptsLabel){
      attemptsLabel.textContent = 'Попыток: ' + count + ' из 2' + (data.best != null ? ' · лучший ' + data.best + ' из ' + PICK : '');
      attemptsLabel.classList.toggle('limit', blocked);
    }
    if (whoNote){
      whoNote.hidden = !blocked;
      whoNote.textContent = blocked ? 'Для этого ФИО попытки закончились: 2 из 2.' : '';
    }
    qs.forEach(function(q){ var b = q.querySelector('[data-answer]'); if (b && !submitted) b.disabled = blocked; });
    return blocked;
  }

  nameInput.addEventListener('input', updateAttempts);
  nameInput.addEventListener('change', updateAttempts);

  qs.forEach(function(q, idx){
    q.addEventListener('input', function(e){ if (e.target.matches('input')){ mark(); q.classList.remove('missing'); var n = q.querySelector('[data-note]'); if (n){ n.hidden = true; n.textContent = ''; } } });
    q.addEventListener('change', function(e){ if (e.target.matches('input')){ mark(); q.classList.remove('missing'); } });
    var short = q.querySelector('.short-answer');
    if (short) short.addEventListener('keydown', function(e){ if (e.key === 'Enter'){ e.preventDefault(); mark(); } });
    var btn = q.querySelector('[data-answer]');
    if (btn) btn.addEventListener('click', function(){ answer(q, idx); });
  });

  function showCard(idx){
    qs[idx].hidden = false;
    qs[idx].scrollIntoView({block:'center', behavior:'smooth'});
  }

  function answer(q, idx){
    if (submitted) return;
    if (!norm(nameInput.value)){
      if (whoNote){ whoNote.hidden = false; whoNote.textContent = 'Укажите ФИО перед началом экзамена.'; }
      nameInput.focus();
      return;
    }
    if (whoNote) whoNote.hidden = true;
    if (updateAttempts()){
      if (whoNote){ whoNote.hidden = false; whoNote.textContent = 'Для этого ФИО попытки закончились: 2 из 2.'; }
      return;
    }
    var note = q.querySelector('[data-note]');
    if (!hasAnswer(q)){
      if (note){ note.hidden = false; note.textContent = q.dataset.type === 'short' ? 'Введите ответ.' : 'Выберите вариант.'; }
      return;
    }
    if (note) note.hidden = true;
    mark();
    var btn = q.querySelector('[data-answer]');
    if (btn){ btn.disabled = true; btn.hidden = true; }
    lockQuestion(q);
    if (idx === last) finish();
    else showCard(idx + 1);
  }

  function finish(){
    if (submitted) return;
    var missing = qs.filter(function(q){ return !hasAnswer(q); });
    if (missing.length){
      qs.forEach(function(q){ q.classList.toggle('missing', !hasAnswer(q)); });
      if (submitNote){ submitNote.hidden = false; submitNote.textContent = 'Без ответа осталось вопросов: ' + missing.length + '. Ответьте на все и завершите экзамен снова.'; }
      if (!missing[0].hidden) missing[0].scrollIntoView({block:'center', behavior:'smooth'});
      return;
    }
    submitted = true;
    if (submitNote) submitNote.hidden = true;
    mark();
    var wrong = [];
    qs.forEach(function(q, i){
      q.classList.remove('missing');
      var ok = questionCorrect(q, i);
      if (ok) right++; else wrong.push(i + 1);
      lockQuestion(q);
      var btn = q.querySelector('[data-answer]'); if (btn) btn.hidden = true;
    });
    var name = nameInput.value.trim();
    var key = norm(name);
    if (key){
      var data = readAttempts(key) || {count: 0, best: 0};
      data.count = (data.count || 0) + 1;
      data.best = Math.max(data.best || 0, right);
      writeAttempts(key, data);
    }
    updateAttempts();
    if (!resultCard) return;
    var total = qs.length;
    var pct = total ? Math.round(right / total * 100) : 0;
    var testMs = (firstAt !== null && lastAt !== null) ? Math.max(0, lastAt - firstAt) : 0;
    resultCard.querySelector('[data-student-name]').textContent = name || 'не указано';
    resultCard.querySelector('[data-modal-result]').textContent = 'Правильных ответов: ' + right + ' из ' + total + ' (' + pct + '%)';
    resultCard.querySelector('[data-modal-wrong]').textContent = wrong.length
      ? 'Вопросы с ошибками: ' + wrong.join(', ') + '. Повторите соответствующие темы дисциплины.'
      : 'Ошибок нет.';
    resultCard.querySelector('[data-test-time]').textContent = fmt(testMs);
    resultCard.querySelector('[data-view-time]').textContent = fmt(performance.now() - openedAt);
    resultCard.hidden = false;
    resultCard.scrollIntoView({block:'center', behavior:'smooth'});
  }

  /* Copy and context menu protection for exam questions. */
  ['copy', 'cut', 'contextmenu', 'dragstart', 'selectstart'].forEach(function(type){
    var area = document.querySelector('[data-quiz-guard]');
    if (!area) return;
    area.addEventListener(type, function(e){
      if (e.target && e.target.closest && e.target.closest('input, textarea')) return;
      e.preventDefault();
    });
  });
})();
"""


def exam_script(bank: dict) -> str:
    payload = json.dumps({"pick": bank.get("pick", DEFAULT_PICK), "questions": bank["questions"]},
                         ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    b64 = base64.b64encode(payload).decode("ascii")
    return (EXAM_SCRIPT_TEMPLATE
            .replace("__decode(EXAM_B64)__", "decode(EXAM_B64)")
            .replace("EXAM_B64", json.dumps(b64)))


def build_exam(source: Path, check_only: bool = False) -> int:
    source = source.resolve()
    data = json.loads(source.read_text(encoding="utf-8"))
    errors = validate_exam(data)
    if errors:
        for err in errors:
            print(f"ERROR {source}: {err}")
        return 1
    course_dir = source.parent
    cj = course_dir / "course.json"
    if not cj.exists():
        print(f"ERROR {source}: course.json not found in {course_dir}")
        return 1
    course = load_course(cj)
    print(f"exam bank OK: {len(data['questions'])} questions, pick {data.get('pick', DEFAULT_PICK)} · {course.get('code', '')} {course.get('title', '')}")
    if check_only:
        return 0
    title = data.get("title") or f"Экзамен по дисциплине «{course.get('title', '')}»"
    accent = course.get("accent", "#D04A28")
    seed = (sum(ord(ch) for ch in course.get("slug", "exam")) % 97) / 97.0
    glyph = course.get("code", "Экзамен")
    top = topbar("lesson", home="../../index.html", year="../index.html", course="index.html")
    body = f"""{top}
<main class="page exam-page">
<header class="hero hero-lesson" data-shader data-accent="{esc(accent)}" data-seed="{seed:.3f}">
<canvas class="shader-bg" width="820" height="300" aria-hidden="true" style="background:linear-gradient(135deg,#08090D,{esc(accent)} 58%,#08090D)"></canvas>
<div class="badges"><span class="pill dark">Экзамен</span><span class="pill">{esc(course.get('code', ''))}</span></div>
<div class="hero-panel"><h1>{esc(title)}</h1><p class="dek">Случайные 20 вопросов из банка в 30. Вопросы и варианты ответов перемешиваются при каждом запуске.</p></div>
<div class="glyph" aria-hidden="true">{esc(glyph)}</div>
</header>
<section class="exam-lead">
<p><b>Как проходит экзамен.</b> Укажите ФИО, затем отвечайте на вопросы по одному. К каждому вопросу даётся один ответ, после нажатия кнопки откроется следующий вопрос. Правильность ответов во время экзамена не показывается.</p>
<div class="exam-stats"><span class="exam-stat">Вопросов: 20</span><span class="exam-stat">Банк: 30</span><span class="exam-stat">Попыток на ФИО: 2</span></div>
</section>
<div class="quiz exam-shell" id="exam" data-quiz-guard>
  <div class="quiz-who">
    <label class="quiz-who-label"><span>ФИО</span>
      <input type="text" class="quiz-name" id="examName" maxlength="80" autocomplete="off" placeholder="Иванов Иван Иванович"></label>
    <span class="quiz-attempts" id="examAttempts">две попытки на экзамен</span>
    <span class="quiz-note" id="examWhoNote" hidden></span>
  </div>
  <div id="examQuestions"></div>
  <p class="quiz-note quiz-submit-note" id="examNote" hidden></p>
  <div class="quiz-result" id="examResult" hidden aria-live="polite">
    <span class="label">Результат экзамена</span><h3>Экзамен завершён</h3>
    <p class="modal-subject">{esc(course.get('code', ''))} {esc(course.get('title', ''))}</p>
    <p class="modal-name-line">ФИО: <b data-student-name></b></p>
    <p class="modal-result" data-modal-result></p>
    <p class="modal-result" data-modal-wrong></p>
    <dl class="modal-times">
      <div><dt>Время выполнения</dt><dd data-test-time>00:00</dd></div>
      <div><dt>Время на странице</dt><dd data-view-time>00:00</dd></div>
    </dl>
  </div>
</div>
</main>"""
    html = page(title, body, accent_vars(course), EXAM_CSS, exam_script(data))
    out = course_dir / "dist" / "exam.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"wrote {out}")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Validate exam.json and build exam.html")
    ap.add_argument("source", help="path to courses/<year>/<code>/exam.json")
    ap.add_argument("--check", action="store_true", help="validate only, do not write exam.html")
    args = ap.parse_args()
    sys.exit(build_exam(Path(args.source), args.check))


if __name__ == "__main__":
    main()
