/* Family Blessing: até 3 primeiros nomes de quem o comprador ama, guardados só no
   aparelho (Library 'family'), e uma oração escrita para cada um. Os nomes entram
   sempre como texto, nunca como HTML. */
(function () {
  'use strict';

  var MAX = 3;
  var form = document.querySelector('[data-family-form]');
  var done = document.querySelector('[data-family-done]');
  var list = document.querySelector('[data-prayers]');
  var template = document.querySelector('[data-prayer-template]');

  // Mesma regra do primeiro nome do comprador: espaços juntos, até 40 letras, e-mail nunca vale.
  function clean(value) {
    var name = String(value == null ? '' : value).replace(/\s+/g, ' ').trim().slice(0, 40);
    return name.indexOf('@') < 0 ? name : '';
  }

  function names() {
    var saved = Library.get('family', []);
    return (Array.isArray(saved) ? saved : []).map(clean).filter(Boolean).slice(0, MAX);
  }

  function draw() {
    var loved = names();
    list.textContent = '';
    loved.forEach(function (name) {
      var prayer = template.content.firstElementChild.cloneNode(true);
      Array.prototype.forEach.call(prayer.querySelectorAll('[data-loved]'), function (el) { el.textContent = name; });
      list.appendChild(prayer);
    });
    Library.fill(list);
    form.hidden = loved.length > 0;
    done.hidden = loved.length === 0;
    done.querySelector('[data-family-count]').textContent = loved.length === 1
      ? 'Your prayer for ' + loved[0] + ' is below.'
      : 'Your ' + loved.length + ' prayers are below: ' + loved.join(', ') + '.';
    Array.prototype.forEach.call(form.elements, function (field) {
      var n = /^loved-(\d)$/.exec(field.name || '');
      if (n) field.value = loved[n[1] - 1] || '';
    });
  }

  form.addEventListener('submit', function (event) {
    event.preventDefault();
    var loved = [1, 2, 3].map(function (n) { return clean(form.elements['loved-' + n].value); }).filter(Boolean);
    if (!loved.length) return;
    Library.set('family', loved);
    draw();
    list.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });

  done.querySelector('[data-family-change]').addEventListener('click', function () {
    form.hidden = false;
    done.hidden = true;
    form.elements['loved-1'].focus();
  });

  // Imprimir uma oração: as outras saem do papel só durante a impressão.
  list.addEventListener('click', function (event) {
    var button = event.target.closest('[data-print-one]');
    if (!button) return;
    var mine = button.closest('[data-prayer]');
    var others = Array.prototype.filter.call(list.children, function (prayer) { return prayer !== mine; });
    others.forEach(function (prayer) { prayer.classList.add('no-print'); });
    window.addEventListener('afterprint', function restore() {
      others.forEach(function (prayer) { prayer.classList.remove('no-print'); });
      window.removeEventListener('afterprint', restore);
    });
    window.print();
  });

  draw();
})();
