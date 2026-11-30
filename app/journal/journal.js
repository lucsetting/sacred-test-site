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

  form.addEventListener('input', function () { show('idle'); });
  form.addEventListener('submit', function (event) {
    event.preventDefault();
    var written = {};
    fields.forEach(function (field) {
      written[field] = form.elements[field].value;
    });
    show(Library.journal.save(written));
  });
})();
