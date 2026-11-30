/* Álbum das Promises: as reveladas com texto e referência, as demais trancadas. */
(function () {
  'use strict';

  var promises = Library.promises;
  var bar = document.querySelector('[data-promises-bar]');
  var count = document.querySelector('[data-promises-count]');
  var note = document.querySelector('[data-promises-note]');
  var list = document.querySelector('[data-promises-revealed]');

  function line(className, text) {
    var el = document.createElement('p');
    el.className = className;
    el.textContent = text;
    return el;
  }

  function render() {
    var revealed = promises.revealed();
    count.textContent = revealed + ' of ' + promises.total + ' promises';
    bar.style.width = Math.max(3, Math.round(100 * revealed / promises.total)) + '%';
    note.textContent = !revealed ? 'Your first promise is waiting. Pray your Script and tap Amen.'
      : Library.mornings.prayedToday() ? 'Pray tomorrow morning to reveal the next one.'
      : 'Pray your Script today to reveal the next one.';

    list.textContent = '';
    // a mais nova primeiro: é a que o comprador volta para reler
    for (var number = revealed; number >= 1; number--) {
      var promise = promises.of(number);
      var card = document.createElement('li');
      card.className = 'card px-5 py-5';
      card.appendChild(line('text-base font-semibold uppercase tracking-[0.14em] text-gold', 'Promise ' + number));
      card.appendChild(line('mt-2 font-serif text-[1.35rem] leading-snug text-white', '“' + promise.text + '”'));
      card.appendChild(line('mt-2 text-lg font-semibold text-gold-strong', promise.ref));
      list.appendChild(card);
    }
  }

  render();
})();
