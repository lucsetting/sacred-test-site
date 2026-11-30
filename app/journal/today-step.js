/* Cartão "Today" da página inicial: o passo "Write my three lines" fica
   marcado como feito no dia em que as três linhas da manhã foram escritas. */
(function () {
  'use strict';

  var CHECK = '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" class="h-5 w-5" aria-hidden="true"><path d="M20 6 9 17l-5-5"></path></svg>';

  function mark() {
    if (!Library.journal.stepDone()) return;
    var dot = document.querySelector('[data-journal-step] .step-dot');
    dot.classList.add('done');
    dot.innerHTML = CHECK;
    dot.nextElementSibling.textContent = 'You wrote your three lines';
  }

  mark();
  // Voltar do Journal pelo botão do navegador traz a página guardada: confere de novo.
  window.addEventListener('pageshow', mark);
})();
