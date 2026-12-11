/* Boas-vindas. A entrada pede só o e-mail e pergunta à função da conta (status): quem já tem senha
   ganha a caixa da senha (com "Forgot password?"); o Comprador da Library sem senha recebe o Link de
   senha no e-mail; quem não comprou ouve que a compra não foi achada. Nunca pergunta o nome, que vem
   da compra. Pelo Link de senha do E-mail da Library (#link=<token>): "Create your password", com o
   e-mail já preenchido. Entrando, volta para a página que foi aberta; na primeira vez no aparelho,
   o caminho passa uma vez pelo passo a passo de instalar. A sessão fica no aparelho até "Sign out".
   Compra reembolsada (status `refunded`, ou library.js com ?refunded): a mensagem de reembolso (ticket 28).
   Sessão sem Comprador da Library (library.js com ?not-found): o aviso de compra não achada. */
(function () {
  'use strict';

  var INSTALL = '/app/welcome/install/';
  var BLOCKED = 'This browser does not let the Library keep you signed in. ' +
    'Allow website data in your browser settings, or open the Library in another browser.';
  var OFFLINE = 'We could not reach your Library. Check your internet and try again.';
  var form = document.querySelector('[data-entry-form]');
  var emailInput = form.elements['email'];
  var passwordBox = form.querySelector('[data-password]');
  var passwordInput = form.elements['password'];
  var submit = form.querySelector('[data-submit]');
  var forgot = form.querySelector('[data-forgot]');
  var error = form.querySelector('[data-error]');
  var asked = ''; // o e-mail cuja senha a caixa está pedindo
  // ?switch: "Use another email" do rodapé; a caixa chega vazia para a outra conta.
  if (!new URLSearchParams(location.search).has('switch')) emailInput.value = Library.email();

  function complain(text, input) {
    error.textContent = text;
    error.hidden = !text;
    submit.disabled = false;
    if (input) input.focus();
  }

  // Mostra um dos avisos de baixo (link enviado, link de senha nova, compra não achada), ou nenhum.
  function note(name) {
    Array.prototype.forEach.call(document.querySelectorAll('[data-note]'), function (el) {
      el.hidden = el.getAttribute('data-note') !== name;
    });
  }

  // Trocou o e-mail: a caixa da senha era do outro, volta a pedir só o e-mail.
  emailInput.addEventListener('input', function () {
    asked = '';
    passwordBox.hidden = true;
    submit.textContent = 'Continue';
    complain('');
    note('');
  });

  function signIn() {
    if (!passwordInput.value) return complain('Please write your password.', passwordInput);
    submit.disabled = true;
    Library.signIn(asked, passwordInput.value).then(function (kept) {
      if (kept) return go();
      complain(BLOCKED);
    }, function (e) {
      if (e.status === 400) return complain('That password is not right. Try again, or tap "Forgot password?".', passwordInput);
      complain(OFFLINE);
    });
  }

  form.addEventListener('submit', function (event) {
    event.preventDefault();
    var email = emailInput.value.trim().toLowerCase();
    if (!/^[^\s@<>"']+@[^\s@<>"']+$/.test(email)) return complain('Please write your full email, with the @ sign.', emailInput);
    complain('');
    note('');
    if (asked === email) return signIn();
    submit.disabled = true;
    Library.account('status', { email: email }).then(function (answer) {
      submit.disabled = false;
      if (answer.state === 'password') {
        asked = email;
        passwordBox.hidden = false;
        submit.textContent = 'Sign in';
        passwordInput.focus();
      } else if (answer.state === 'link_sent') {
        document.querySelector('[data-sent-to]').textContent = email;
        note('sent');
      } else if (answer.state === 'not_found') {
        note('not-found');
      } else if (answer.state === 'refunded') {
        refunded();
      } else {
        complain(OFFLINE);
      }
    }, function () {
      complain(OFFLINE);
    });
  });

  // "Forgot password?": a função manda um Link de senha novo para o e-mail da caixa da senha.
  forgot.addEventListener('click', function () {
    forgot.disabled = true;
    complain('');
    Library.account('forgot', { email: asked }).then(function () {
      note('forgot');
    }, function () {
      complain('We could not send the link. Check your internet and try again.');
    }).then(function () { forgot.disabled = false; });
  });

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
  else if (new URLSearchParams(location.search).has('not-found')) note('not-found');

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
    // Link de antes da senha (página de obrigado, E-mail da Library antigo), com o nome e o e-mail
    // depois do #: cai na entrada com o e-mail preenchido. O nome não serve mais; o endereço sai do histórico.
    history.replaceState(null, '', location.pathname + location.search);
    if (handoff.get('email')) emailInput.value = handoff.get('email').trim();
  }
})();
