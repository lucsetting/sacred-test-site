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

  document.querySelector('[data-today]').textContent = new Date().toLocaleDateString('en-US', {
    weekday: 'long', month: 'long', day: 'numeric'
  });

  var entry = Library.journal.entry();
  Object.keys(entry).forEach(function (field) {
    form.elements[field].value = entry[field];
  });

  form.addEventListener('input', function () { show('idle'); });
  form.addEventListener('submit', function (event) {
    event.preventDefault();
    var written = {};
    Object.keys(entry).forEach(function (field) {
      written[field] = form.elements[field].value;
    });
    show(Library.journal.save(written));
  });
})();
