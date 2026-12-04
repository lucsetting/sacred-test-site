/* Boas-vindas: pede o e-mail e o primeiro nome e volta para a página que foi aberta.
   Na primeira vez no aparelho, o caminho passa uma vez pelo passo a passo de instalar.
   A página de obrigado manda o comprador já com os dois no link (#name=…&email=…):
   aí a entrada acontece sozinha, sem mostrar as caixas. */
(function () {
  'use strict';

  var INSTALL = '/app/welcome/install/';
  var form = document.querySelector('form');
  var emailInput = form.elements['email'];
  var nameInput = form.elements['first-name'];
  var error = form.querySelector('[data-error]');
  // ?switch: "Use another email" do rodapé; as caixas chegam vazias para a outra conta.
  if (!new URLSearchParams(location.search).has('switch')) {
    emailInput.value = Library.email();
    nameInput.value = Library.name();
  }

  function complain(input, text) {
    error.textContent = text;
    error.hidden = false;
    input.focus();
  }

  function enter() {
    if (!Library.setEmail(emailInput.value)) {
      return complain(emailInput, 'Please write your full email, with the @ sign.');
    }
    if (nameInput.value.indexOf('@') >= 0) {
      nameInput.value = '';
      return complain(nameInput, 'Please write only your first name here, like Mary. Your email goes in the box above.');
    }
    if (!Library.setName(nameInput.value)) {
      nameInput.value = '';
      return complain(nameInput, 'Please write your first name, like Mary.');
    }
    error.hidden = true;
    var next = Library.install.next();
    // No iPhone, o ícone da tela inicial costuma guardar tudo separado do Safari: quem usa
    // no Safari e instala depois recomeça do zero. Por isso instalar vem logo depois do nome.
    var first = !Library.get('install');
    Library.set('install', true);
    if (first && !Library.install.installed() && next.indexOf(INSTALL) !== 0) {
      next = INSTALL + '?next=' + encodeURIComponent(next);
    }
    location.replace(next);
  }

  form.addEventListener('submit', function (event) {
    event.preventDefault();
    enter();
  });

  // Vindo da página de obrigado: o link traz o e-mail e o nome depois do #, que não sai do aparelho.
  var handoff = new URLSearchParams(location.hash.slice(1));
  if (handoff.get('name') || handoff.get('email')) {
    history.replaceState(null, '', location.pathname + location.search);
    if (handoff.get('email')) emailInput.value = handoff.get('email');
    if (handoff.get('name')) nameInput.value = handoff.get('name');
    enter();   // faltando ou errado, as caixas ficam na tela com o aviso, para corrigir
  }
})();
