/* Página da Journey: desenha o caminho do comprador a partir das Mornings. */
(function () {
  'use strict';

  var journey = Library.journey;
  var mornings = Library.mornings;
  var PLANTS = ['Your ground is ready', 'Your seed', 'Your sprout', 'Your first flower', 'Your tree', 'Your tree in fruit'];
  var CHIP = 'flex items-center gap-2 rounded-xl px-3 py-2 text-base leading-tight ';
  var MEDAL = 'flex h-16 w-16 items-center justify-center rounded-full border-2 text-3xl ';

  function part(name) { return document.querySelector('[data-journey-' + name + ']'); }

  function write(name, text) { part(name).textContent = text; }

  function draw(name, picture) {
    var place = part(name);
    place.textContent = '';
    place.appendChild(picture);
  }

  // O rótulo de um passo do caminho: por começar, em andamento ou completo.
  function step(done, all) { return done >= all ? 'Completed' : done ? 'Continue' : 'Begin'; }

  // Um cartão de marca (Seal, "Seven in a row"): apagado ou conquistado, com a linha de baixo.
  function mark(name, earned, line) {
    var card = part(name);
    card.children[0].className = MEDAL + (earned ? 'border-gold bg-gold/15' : 'border-line opacity-50 grayscale');
    card.children[2].textContent = line;
  }

  function render() {
    var total = mornings.total();
    var season = journey.season(total);
    var streak = journey.streak();
    var best = journey.best();
    var lit = Math.min(total, 7);

    draw('plant', journey.plantSvg(journey.plant(total), { size: 170 }));
    write('plant-name', PLANTS[journey.plant(total)]);
    write('season', 'Season of ' + season.name);
    write('prayed', (total === 1 ? '1 morning prayed' : total + ' mornings prayed') + (streak >= 2 ? ' · ' + streak + ' in a row' : ''));
    write('best', 'Best: ' + best + ' in a row');
    part('best').hidden = best < 2 || best <= streak;
    // a barra enche dentro da estação, até a próxima
    part('bar').style.width = (season.next ? Math.max(4, Math.round(100 * (total - season.from) / (season.next.from - season.from))) : 100) + '%';
    write('next', season.next
      ? (season.left === 1 ? '1 more morning' : season.left + ' more mornings') + ' to the Season of ' + season.next.name
      : 'You have reached the harvest. Keep the mornings: the tree keeps giving.');
    Array.prototype.forEach.call(part('seasons').children, function (chip, i) {
      chip.className = CHIP + (i <= season.index ? 'bg-gold/20 text-gold-strong' : 'bg-white/5 text-faint');
      if (i === season.index) chip.setAttribute('aria-current', 'step');
      else chip.removeAttribute('aria-current');
    });

    draw('lamps', mornings.lamps(lit, { size: 26 }));
    write('candles', lit + ' of 7 candles');
    write('go', step(total, 7));

    var days = Library.blueprint.done();
    var path = Library.blueprint.total;
    write('blueprint-days', days + ' of ' + path + ' days');
    part('blueprint-bar').style.width = Math.max(3, Math.round(100 * days / path)) + '%';
    write('blueprint-go', step(days, path));

    mark('seal', !!journey.sealDate(), journey.sealDate() ? 'See my Seal' : lit + ' of 7 mornings prayed');
    mark('row', journey.sevenInARow(), journey.sevenInARow() ? 'You prayed seven mornings without missing one.' : 'Pray seven mornings without missing one.');

    write('promises', Library.promises.revealed() + ' of ' + Library.promises.total + ' promises');
    var written = Library.journal.days();
    write('journal', written === 1 ? '1 day written' : written + ' days written');
    write('reminder', Library.reminder.hour() === null ? 'Not set yet' : 'Every day at ' + Library.reminder.label());
  }

  render();
  // A página pode ficar aberta de um dia para o outro, ou voltar pelo botão de voltar.
  document.addEventListener('visibilitychange', render);
  window.addEventListener('pageshow', render);
})();
