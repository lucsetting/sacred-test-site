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

  // O dia desta página: é nele que as linhas são gravadas, mesmo que o
  // comprador salve depois da meia-noite com a página ainda aberta.
  var shown = Library.today();
  document.querySelector('[data-today]').textContent = dayName(Library.date(shown));

  var fields = Object.keys(Library.journal.entry(shown));
  var loaded = {}; // o que cada campo tinha ao abrir a página ou ao salvar por último

  // keepTyped: ao abrir, o que o comprador já digitou antes de este script rodar (rede
  // lenta) fica no campo e conta como mexido; nunca é trocado pelo que estava salvo.
  function fill(keepTyped) {
    var entry = Library.journal.entry(shown);
    fields.forEach(function (field) {
      var el = form.elements[field];
      loaded[field] = entry[field];
      if (!(keepTyped && el.value !== el.defaultValue)) el.value = entry[field];
    });
  }

  // Só as linhas em que o comprador mexeu nesta página.
  function touched() {
    var written = {};
    fields.forEach(function (field) {
      if (form.elements[field].value !== loaded[field]) written[field] = form.elements[field].value;
    });
    return written;
  }

  function save() {
    var state = Library.journal.save(touched(), shown);
    // o que outra aba gravou nas linhas em que esta não mexeu passa a aparecer aqui
    if (state === 'step' || state === 'saved') fill();
    show(state);
    return state;
  }

  fill(true);

  var past = Library.journal.past();
  var list = document.querySelector('[data-past]');
  past.forEach(function (day) {
    var item = add(list, 'li', 'card px-5 py-4', '');
    add(item, 'p', 'font-serif text-xl text-gold-strong', dayName(Library.date(day.date)));
    fields.forEach(function (field) {
      if (!day[field]) return;
      add(item, 'p', 'mt-3 text-base text-faint', form.elements[field].labels[0].textContent);
      add(item, 'p', 'whitespace-pre-wrap break-words text-lg leading-relaxed text-ink', day[field]);
    });
  });
  list.hidden = !past.length;
  document.querySelector('[data-past-reread]').hidden = !past.length;
  document.querySelector('[data-past-empty]').hidden = !!past.length;

  // Journal deixado aberto de um dia para o outro: ao voltar, abre no dia novo.
  // O que foi digitado e não salvo fica antes guardado no dia em que foi
  // escrito; se o aparelho não guardar, a página fica como está, com o aviso.
  Library.onShow(function () {
    if (Library.today() === shown) return;
    if (Object.keys(touched()).length && save() === 'failed') return;
    form.reset(); // para o navegador não devolver as linhas de ontem aos campos do dia novo
    location.reload();
  });

  form.addEventListener('input', function () { show('idle'); });
  form.addEventListener('submit', function (event) {
    event.preventDefault();
    if (save() === 'step') Library.chime('tap');
  });
})();
