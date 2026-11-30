/* Página inicial, cartão "Today": em qual Morning o comprador está, as sete
   velas e o passo 1 (rezar o Script), por fazer ou feito hoje. */
(function () {
  'use strict';

  var mornings = Library.mornings;
  var title = document.querySelector('[data-today-morning]');
  var lamps = document.querySelector('[data-today-lamps]');
  var todo = document.querySelector('[data-today-step-script="todo"]');
  var done = document.querySelector('[data-today-step-script="done"]');

  function render() {
    var total = mornings.total();
    var prayed = mornings.prayedToday();
    var morning = prayed ? total : total + 1;
    title.textContent = 'Morning ' + morning + (morning <= 7 ? ' of 7' : '');
    lamps.textContent = '';
    lamps.appendChild(mornings.lamps(Math.min(total, 7), { next: !prayed, size: 32 }));
    todo.hidden = prayed;
    done.hidden = !prayed;
  }

  render();
  // A página pode ficar aberta de um dia para o outro, ou voltar pelo botão de voltar.
  document.addEventListener('visibilitychange', render);
  window.addEventListener('pageshow', render);
})();
