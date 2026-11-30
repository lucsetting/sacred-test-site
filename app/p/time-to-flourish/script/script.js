/* Página do Script: trocar o nome, imprimir, Amen e a celebração. */
(function () {
  'use strict';

  // Trocar o nome: o formulário abre no lugar da pergunta, como na Library antiga.
  var form = document.querySelector('[data-name-form]');
  var ask = document.querySelector('[data-name-ask]');
  var field = form.elements['first-name'];
  var save = form.querySelector('button:not([type])');

  function showForm(open) {
    form.hidden = !open;
    ask.hidden = open;
    if (open) {
      field.value = Library.name();
      save.disabled = false;
      field.focus();
    }
  }

  ask.querySelector('button').addEventListener('click', function () { showForm(true); });
  form.querySelector('[data-name-cancel]').addEventListener('click', function () { showForm(false); });
  field.addEventListener('input', function () { save.disabled = !field.value.trim(); });
  form.addEventListener('submit', function (event) {
    event.preventDefault();
    if (Library.setName(field.value)) showForm(false);
  });

  document.querySelector('[data-print]').addEventListener('click', function () { window.print(); });
})();
