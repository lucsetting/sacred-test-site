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
  var journey = Library.journey;
  var amen = document.querySelector('[data-amen]');
  var done = document.querySelector('[data-amen-done]');
  var celebration = document.querySelector('[data-celebration]');
  var behind = document.querySelector('main'); // o Script, atrás da celebração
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
  // O que a celebração diz quando a planta da Journey muda de desenho.
  var GREW = ['', 'Your seed is in the ground.', 'Your seed has sprouted.', 'Your first flower has opened.', 'Your tree is growing strong.', 'It is harvest time.'];

  done.insertBefore(mornings.lamp({ lit: true, size: 44 }), done.firstChild);

  function part(name) { return celebration.querySelector('[data-celebration-' + name + ']'); }

  // Fecha a celebração: o Script atrás dela volta a rolar e a ser alcançado.
  function closeCelebration() {
    celebration.hidden = true;
    behind.inert = false;
    document.body.style.overflow = '';
  }

  function render() {
    var prayed = mornings.prayedToday();
    // Celebração deixada aberta de um dia para o outro: hoje ainda não foi
    // rezado, e ela não pode cobrir o Amen.
    if (!prayed) closeCelebration();
    amen.hidden = prayed;
    done.hidden = !prayed;
    done.querySelector('[data-morning-total]').textContent = mornings.total();
    done.querySelector('[data-amen-journal]').hidden = Library.journal.stepDone();
  }

  function celebrate(morning) {
    var total = morning.total;
    var lit = Math.min(total, 7);
    var streak = journey.streak();
    var plant = journey.plant(total);
    var sealed = journey.sealDate() === morning.date; // a sétima Morning é a de hoje
    var grown = part('plant').querySelector('svg');
    // a página pode ter ficado aberta desde a celebração de ontem: começa do zero
    part('lamp').textContent = '';
    part('lamps').textContent = '';
    if (grown) grown.remove();
    part('plant').hidden = true;
    celebration.setAttribute('aria-label', 'Amen, ' + Library.name() + '.');
    part('lamp').appendChild(mornings.lamp({ lit: true, fresh: true, size: 104 }));
    part('count').textContent = total <= 7 ? 'Candle ' + total + ' of 7 is lit' : 'Morning ' + total;
    part('streak').textContent = streak + ' mornings in a row';
    part('streak').hidden = streak < 2;
    part('lamps').appendChild(mornings.lamps(lit, { fresh: total <= 7 ? lit : 0, size: 36 }));
    part('seal').hidden = !sealed;
    if (plant !== journey.plant(total - 1)) {
      part('plant').insertBefore(journey.plantSvg(plant, { size: 72, fresh: true }), part('plant').firstChild);
      part('plant').querySelector('p').textContent = GREW[plant];
      part('plant').hidden = false;
    }
    part('line').textContent = '“' + (LINES[total - 1] || LINE_AFTER) + '”';
    part('to-seal').hidden = !sealed;
    part('to-journal').hidden = sealed || Library.journal.stepDone();
    celebration.hidden = false;
    behind.inert = true;
    celebration.focus();
    document.body.style.overflow = 'hidden';
    Library.chime(sealed ? 'seal' : 'amen');
  }

  amen.querySelector('button').addEventListener('click', function () {
    var morning = mornings.pray();
    render();
    if (morning.isNew) celebrate(morning);
  });

  // Esc fecha a celebração e deixa o comprador no aviso de que já rezou hoje.
  document.addEventListener('keydown', function (event) {
    if (event.key !== 'Escape' || celebration.hidden) return;
    closeCelebration();
    done.tabIndex = -1;
    done.focus();
  });

  // A página pode ficar aberta de um dia para o outro (Library instalada no celular).
  Library.onShow(render);
})();
