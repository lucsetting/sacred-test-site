/* Página do Seal: antes de 7 Mornings, quantas já foram rezadas. */
(function () {
  'use strict';

  var mornings = Library.mornings;
  var waiting = document.querySelector('[data-seal-waiting]');
  var lamps = waiting.querySelector('[data-seal-lamps]');

  function render() {
    var total = mornings.total();
    waiting.querySelector('[data-seal-prayed]').textContent = total;
    lamps.textContent = '';
    lamps.appendChild(mornings.lamps(Math.min(total, 7), { next: true, size: 32 }));
  }

  render();
  // A página pode ficar aberta de um dia para o outro, ou voltar pelo botão de voltar.
  document.addEventListener('visibilitychange', render);
  window.addEventListener('pageshow', render);
})();
