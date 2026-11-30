/* Boas-vindas: pede o primeiro nome e volta para a página que foi aberta.
   Na primeira vez no aparelho, o caminho passa uma vez pelo passo a passo de instalar. */
(function () {
  'use strict';

  var INSTALL = '/app/welcome/install/';
  var form = document.querySelector('form');
  var input = form.elements['first-name'];
  input.value = Library.name();

  form.addEventListener('submit', function (event) {
    event.preventDefault();
    if (!Library.setName(input.value)) {
      input.value = '';
      input.focus();
      return;
    }
    var next = Library.install.next();
    // No iPhone, o ícone da tela inicial costuma guardar tudo separado do Safari: quem usa
    // no Safari e instala depois recomeça do zero. Por isso instalar vem logo depois do nome.
    var first = !Library.get('install');
    Library.set('install', true);
    if (first && !Library.install.installed() && next.indexOf(INSTALL) !== 0) {
      next = INSTALL + '?next=' + encodeURIComponent(next);
    }
    location.replace(next);
  });
})();
