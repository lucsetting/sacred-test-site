/* Páginas dos produtos: botão de imprimir, dias marcados e linhas escritas.
   Tudo fica guardado só no aparelho, por window.Library:
   - <input type="checkbox" data-track="<lista>" value="<dia>">  -> Library 'tracks'
   - <textarea data-note="<chave única no site>">               -> Library 'notes' (privado)
   Carregado no fim da página, depois do conteúdo. */
(function () {
  'use strict';

  Array.prototype.forEach.call(document.querySelectorAll('[data-print]'), function (button) {
    button.addEventListener('click', function () { window.print(); });
  });

  // Aviso único quando o aparelho não guarda: o comprador copia o que escreveu antes de sair.
  var warned = false;
  function save(key, value) {
    if (Library.set(key, value) || warned) return;
    warned = true;
    var note = document.createElement('p');
    note.className = 'no-print card mt-6 border-gold/60 px-5 py-4 text-lg text-gold-strong';
    note.setAttribute('role', 'status');
    note.textContent = 'This phone is not keeping what you mark or write on this page. ' +
      'Copy anything you wrote somewhere safe before you close it.';
    document.querySelector('main').appendChild(note);
  }

  function own(object, key) { return Object.prototype.hasOwnProperty.call(object, key); }

  var tracks = Library.get('tracks', {});
  Array.prototype.forEach.call(document.querySelectorAll('input[data-track]'), function (box) {
    var list = box.getAttribute('data-track');
    function keep() {
      var all = Library.get('tracks', {});
      var days = (own(all, list) ? all[list] : []).filter(function (day) { return day !== box.value; });
      if (box.checked) days.push(box.value);
      all[list] = days;
      save('tracks', all);
    }
    // tocado antes de este script rodar (rede lenta): vale o toque, e ele é guardado
    if (box.checked !== box.defaultChecked) keep();
    else box.checked = own(tracks, list) && tracks[list].indexOf(box.value) >= 0;
    box.addEventListener('change', keep);
  });

  var notes = Library.get('notes', {});
  Array.prototype.forEach.call(document.querySelectorAll('textarea[data-note]'), function (field) {
    var key = field.getAttribute('data-note');
    function keep() {
      var all = Library.get('notes', {});
      all[key] = field.value;
      save('notes', all);
    }
    // digitado antes de este script rodar (rede lenta): vale o que foi digitado, e é guardado
    if (field.value !== field.defaultValue) keep();
    else if (own(notes, key)) field.value = notes[key];
    field.addEventListener('input', keep);
  });
})();
