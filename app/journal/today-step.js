/* Cartão "Today" da página inicial: o passo "Write my three lines" fica
   marcado como feito no dia em que as três linhas da manhã foram escritas. */
(function () {
  'use strict';

  var CHECK = '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" class="h-5 w-5" aria-hidden="true"><path d="M20 6 9 17l-5-5"></path></svg>';

  var dot = document.querySelector('[data-journal-step] .step-dot');
  var label = dot.nextElementSibling;
  // o passo por fazer, como a página o traz escrito
  var number = dot.textContent;
  var todo = label.textContent;

  function draw() {
    var done = Library.journal.stepDone();
    dot.classList.toggle('done', done);
    if (done) dot.innerHTML = CHECK;
    else dot.textContent = number;
    label.textContent = done ? 'You wrote your three lines' : todo;
  }

  // A página pode ficar aberta de um dia para o outro, ou voltar pelo botão de
  // voltar do navegador depois de o comprador escrever no Journal.
  Library.onShow(draw);
})();
