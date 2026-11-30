/* Álbum das Promises: as reveladas com texto e referência, as demais trancadas. */
(function () {
  'use strict';

  var promises = Library.promises;
  var bar = document.querySelector('[data-promises-bar]');
  var count = document.querySelector('[data-promises-count]');
  var note = document.querySelector('[data-promises-note]');
  var list = document.querySelector('[data-promises-revealed]');
  var places = document.querySelectorAll('[data-promises-album] > li');
  var PLACE = 'flex aspect-[4/5] flex-col items-center justify-center rounded-xl border text-base font-semibold ';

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
      : revealed === promises.total ? 'Your album is complete.'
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

    // as 40 casas: reveladas em dourado cheio e sem cadeado, a próxima com a borda
    // dourada, as demais trancadas
    Array.prototype.forEach.call(places, function (place, i) {
      var open = i < revealed;
      place.className = PLACE + (open ? 'border-gold bg-gold text-[#1b1403]'
        : i === revealed ? 'border-gold/80 bg-gold/10 text-gold-strong'
        : 'border-line bg-white/5 text-faint');
      place.querySelector('svg').classList.toggle('hidden', open);
    });
  }

  render();
  // O álbum pode ficar aberto enquanto o comprador reza em outra aba, ou de um dia para o outro.
  document.addEventListener('visibilitychange', render);
  window.addEventListener('pageshow', render);
})();
