/* Página do Journal: o formulário de hoje e o aviso depois de salvar. */
(function () {
  'use strict';

  var form = document.querySelector('[data-journal]');
  var button = form.querySelector('button');
  var states = form.querySelectorAll('[data-state]');
  var saveClass = button.className;
  // Depois que o passo fica feito, o botão de salvar vira secundário, como na Library antiga.
  var quietClass = 'w-full text-lg flex min-h-[3.25rem] items-center justify-center rounded-full border border-gold/60 font-semibold text-gold-strong';

  function show(state) {
    Array.prototype.forEach.call(states, function (el) {
      el.hidden = el.getAttribute('data-state') !== state;
    });
    button.className = state === 'step' ? quietClass : saveClass;
  }

  // O sino suave da Library antiga (playChime "tap"): um lá de 880 Hz com três
  // harmônicos, feito na hora com WebAudio, e uma vibração curta.
  var audio = null;
  function chime() {
    try {
      audio = audio || new (window.AudioContext || window.webkitAudioContext)();
      if (audio.state === 'suspended') audio.resume();
      var at = audio.currentTime + 0.03;
      var bell = audio.createGain();
      bell.gain.setValueAtTime(0.0001, at);
      bell.gain.exponentialRampToValueAtTime(0.11, at + 0.015);
      bell.gain.exponentialRampToValueAtTime(0.0001, at + 1.1);
      bell.connect(audio.destination);
      [[1, 1], [2, 0.32], [2.76, 0.16], [5.4, 0.05]].forEach(function (partial) {
        var tone = audio.createOscillator();
        var level = audio.createGain();
        tone.type = 'sine';
        tone.frequency.value = 880 * partial[0];
        level.gain.value = partial[1];
        tone.connect(level);
        level.connect(bell);
        tone.start(at);
        tone.stop(at + 1.15);
      });
    } catch (e) {}
    try { navigator.vibrate(24); } catch (e) {}
  }

  // "Sunday, November 29"; o ano só aparece quando não é o ano corrente.
  function dayName(date) {
    var format = { weekday: 'long', month: 'long', day: 'numeric' };
    if (date.getFullYear() !== new Date().getFullYear()) format.year = 'numeric';
    return date.toLocaleDateString('en-US', format);
  }

  function add(parent, tag, className, text) {
    var el = parent.appendChild(document.createElement(tag));
    el.className = className;
    el.textContent = text;
    return el;
  }

  document.querySelector('[data-today]').textContent = dayName(new Date());

  var entry = Library.journal.entry();
  var fields = Object.keys(entry);
  fields.forEach(function (field) {
    form.elements[field].value = entry[field];
  });

  var past = Library.journal.past();
  var list = document.querySelector('[data-past]');
  past.forEach(function (day) {
    var ymd = day.date.split('-');
    var item = add(list, 'li', 'card px-5 py-4', '');
    add(item, 'p', 'font-serif text-xl text-gold-strong', dayName(new Date(ymd[0], ymd[1] - 1, ymd[2])));
    fields.forEach(function (field) {
      if (!day[field]) return;
      add(item, 'p', 'mt-3 text-base text-faint', form.elements[field].labels[0].textContent);
      add(item, 'p', 'whitespace-pre-wrap break-words text-lg leading-relaxed text-ink', day[field]);
    });
  });
  list.hidden = !past.length;
  document.querySelector('[data-past-reread]').hidden = !past.length;
  document.querySelector('[data-past-empty]').hidden = !!past.length;

  // Journal deixado aberto de um dia para o outro: ao voltar, abre no dia novo,
  // para as linhas de ontem não serem gravadas de novo como as de hoje.
  var shown = Library.today();
  function turnDay() {
    if (!document.hidden && Library.today() !== shown) location.reload();
  }
  document.addEventListener('visibilitychange', turnDay);
  window.addEventListener('pageshow', turnDay);

  form.addEventListener('input', function () { show('idle'); });
  form.addEventListener('submit', function (event) {
    event.preventDefault();
    var written = {};
    fields.forEach(function (field) {
      written[field] = form.elements[field].value;
    });
    var state = Library.journal.save(written);
    show(state);
    if (state === 'step') chime();
  });
})();
