/* Boas-vindas. Pelo Link de senha do E-mail da Library (#link=<token>): "Create your password",
   com o e-mail já preenchido; a senha criada, entra com e-mail e senha e volta para a página que
   foi aberta. Na primeira vez no aparelho, o caminho passa uma vez pelo passo a passo de instalar.
   Sem o link, as caixas antigas de e-mail e primeiro nome (o ticket 27 troca pela entrada com senha);
   elas não abrem a Library sem sessão. Compra reembolsada: a mensagem de reembolso (ticket 28). */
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
    // A função da conta diz como seguir com este e-mail. Reembolsado: a mensagem de reembolso (ticket 28).
    // Sem internet, segue como antes.
    Library.account('status', { email: Library.email() }).then(function (answer) {
      if (answer && answer.state === 'refunded') refunded();
      else checkName();
    }, checkName);
  }

  function checkName() {
    if (nameInput.value.indexOf('@') >= 0) {
      nameInput.value = '';
      return complain(nameInput, 'Please write only your first name here, like Mary. Your email goes in the box above.');
    }
    if (!Library.setName(nameInput.value)) {
      nameInput.value = '';
      return complain(nameInput, 'Please write your first name, like Mary.');
    }
    error.hidden = true;
    go();
  }

  // Segue para onde o comprador ia. replace: o endereço com o token do link sai do histórico.
  function go() {
    var next = Library.install.next();
    // No iPhone, o ícone da tela inicial costuma guardar tudo separado do Safari: quem usa
    // no Safari e instala depois recomeça do zero. Por isso instalar vem logo depois de entrar.
    var first = !Library.get('install');
    Library.set('install', true);
    if (first && !Library.install.installed() && next.indexOf(INSTALL) !== 0) {
      next = INSTALL + '?next=' + encodeURIComponent(next);
    }
    location.replace(next);
  }

  // Compra reembolsada (ticket 28): a Library fecha, com o e-mail do suporte. Vem da resposta do status na
  // entrada, ou de library.js, que tira a sessão de quem foi reembolsado e traz para ?refunded.
  function refunded() {
    document.querySelector('[data-entry]').hidden = true;
    document.querySelector('[data-create]').hidden = true;
    document.querySelector('[data-refunded]').hidden = false;
  }
  if (new URLSearchParams(location.search).has('refunded')) refunded();

  form.addEventListener('submit', function (event) {
    event.preventDefault();
    enter();
  });

  // Link de senha: o token vem depois do #, que não sai do aparelho.
  var handoff = new URLSearchParams(location.hash.slice(1));
  var token = handoff.get('link');
  if (token) {
    var create = document.querySelector('[data-create]');
    var createForm = create.querySelector('form');
    var createError = create.querySelector('[data-create-error]');
    var password = createForm.elements['new-password'];
    var button = createForm.querySelector('button');
    var created = false; // a senha já foi criada: tentar de novo só entra
    var LINK_ERRORS = {
      used: 'This link was already used to create your password.',
      invalid: 'This link is not valid. Please tap the button in your Library email again.',
      refunded: 'This purchase was refunded, so the Library is closed.'
    };
    var WEAK = 'Please choose a password with at least 6 letters or numbers.';

    var say = function (text, closeForm) {
      createError.textContent = text;
      createError.hidden = false;
      if (closeForm) createForm.hidden = true;
      button.disabled = false;
    };
    // O link morto fecha o formulário; outro erro (sem internet) deixa tentar de novo.
    var linkFailed = function (e, offline) {
      if (LINK_ERRORS[e.error]) say(LINK_ERRORS[e.error], true);
      else say(offline, false);
    };

    document.querySelector('[data-entry]').hidden = true;
    create.hidden = false;
    Library.account('link', { token: token }).then(function (answer) {
      createForm.elements['email'].value = answer.email;
      createForm.hidden = false;
      password.focus();
    }, function (e) {
      linkFailed(e, 'We could not open your link. Check your internet and try again.');
    });

    var signIn = function () {
      return Library.signIn(createForm.elements['email'].value, password.value).then(function (kept) {
        if (kept) return go();
        say('Your password is ready, but this browser does not let the Library keep you signed in. ' +
          'Allow website data in your browser settings, or open the button in your email in another browser.', true);
      }, function () {
        say('Your password is ready. We could not open your Library. Check your internet and try again.', false);
      });
    };

    createForm.addEventListener('submit', function (event) {
      event.preventDefault();
      createError.hidden = true;
      if (password.value.length < 6) {
        password.focus();
        return say(WEAK, false);
      }
      button.disabled = true;
      if (created) return signIn();
      Library.account('set_password', { token: token, password: password.value }).then(function () {
        created = true;
        return signIn();
      }, function (e) {
        if (e.error === 'weak') return say(WEAK, false);
        linkFailed(e, 'We could not save your password. Check your internet and try again.');
      });
    });
  } else if (handoff.get('name') || handoff.get('email')) {
    // Vindo da página de obrigado (links de antes da senha): o link traz o e-mail e o nome depois do #.
    history.replaceState(null, '', location.pathname + location.search);
    if (handoff.get('email')) emailInput.value = handoff.get('email');
    if (handoff.get('name')) nameInput.value = handoff.get('name');
    enter();   // faltando ou errado, as caixas ficam na tela com o aviso, para corrigir
  }
})();
