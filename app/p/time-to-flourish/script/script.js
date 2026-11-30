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

  // Amen: registra a Morning de hoje. A primeira do dia abre a celebração.
  var mornings = Library.mornings;
  var amen = document.querySelector('[data-amen]');
  var done = document.querySelector('[data-amen-done]');
  var celebration = document.querySelector('[data-celebration]');
  // O que Jesus diz na celebração, da 1ª à 7ª Morning, e depois dela.
  var LINES = [
    'You came. That is all I asked of you today.',
    'You came back. I was waiting for you.',
    'Three mornings. Your seed is already breaking open.',
    'I hear every word you say to me.',
    'Do not look at what is missing. Look at how far you have come.',
    'One more morning. Stay close to me.',
    'Seven mornings. Well done. Now keep walking with me.'
  ];
  var LINE_AFTER = 'I am with you this morning, and every morning.';

  done.insertBefore(mornings.lamp({ lit: true, size: 44 }), done.firstChild);

  function render() {
    var prayed = mornings.prayedToday();
    amen.hidden = prayed;
    done.hidden = !prayed;
    done.querySelector('[data-morning-total]').textContent = mornings.total();
  }

  function part(name) { return celebration.querySelector('[data-celebration-' + name + ']'); }

  function celebrate(total) {
    var lit = Math.min(total, 7);
    celebration.setAttribute('aria-label', 'Amen, ' + Library.name() + '.');
    part('lamp').appendChild(mornings.lamp({ lit: true, fresh: true, size: 104 }));
    part('count').textContent = total <= 7 ? 'Candle ' + total + ' of 7 is lit' : 'Morning ' + total;
    part('lamps').appendChild(mornings.lamps(lit, { fresh: total <= 7 ? lit : 0, size: 36 }));
    part('line').textContent = '“' + (LINES[total - 1] || LINE_AFTER) + '”';
    celebration.hidden = false;
    celebration.focus();
    document.body.style.overflow = 'hidden';
    Library.chime('amen');
  }

  amen.querySelector('button').addEventListener('click', function () {
    var morning = mornings.pray();
    render();
    if (morning.isNew) celebrate(morning.total);
  });

  render();
  // A página pode ficar aberta de um dia para o outro (Library instalada no celular).
  document.addEventListener('visibilitychange', render);
  window.addEventListener('pageshow', render);
})();
