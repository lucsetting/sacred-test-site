/* Instalar no celular: as abas iPhone e Android, o que muda em cada aparelho
   e o botão de um toque do Android. */
(function () {
  'use strict';

  var each = function (selector, fn) {
    Array.prototype.forEach.call(document.querySelectorAll(selector), fn);
  };
  var oneTap = document.querySelector('[data-one-tap]');
  var agent = navigator.userAgent || '';
  var apple = /iphone|ipad|ipod/i.test(agent);
  var android = /android/i.test(agent);
  var inApp = /FBAN|FBAV|FB_IAB|Instagram|GSA\/|Line\/|; wv\)/i.test(agent); // aberta dentro de outro aplicativo
  var phone;
  var offer = null; // o aviso do navegador de que dá para instalar (beforeinstallprompt)

  function show(chosen) {
    phone = chosen;
    each('[role="tab"]', function (tab) {
      var on = tab.getAttribute('data-phone') === phone;
      tab.setAttribute('aria-selected', on);
      tab.classList.toggle('bg-gold', on);
      tab.classList.toggle('text-[#1b1403]', on);
      tab.classList.toggle('text-gold-strong', !on);
    });
    each('[data-steps]', function (steps) {
      steps.hidden = steps.getAttribute('data-steps') !== phone;
    });
    oneTap.hidden = !(phone === 'android' && offer);
  }

  // Quem já tem a Library na tela inicial não precisa do passo a passo.
  function allSet() {
    document.querySelector('[data-step]').hidden = true;
    document.querySelector('h1').textContent = "You're all set";
    each('[data-view]', function (view) {
      view.hidden = view.getAttribute('data-view') !== 'installed';
    });
  }

  // "Done", "Skip for now" e "Open my library" seguem para onde o comprador ia.
  each('[data-next]', function (link) { link.setAttribute('href', Library.install.next()); });

  each('[role="tab"]', function (tab) {
    tab.addEventListener('click', function () { show(tab.getAttribute('data-phone')); });
  });
  show(android ? 'android' : 'iphone');

  // No iPhone o ícone costuma guardar os dados separado do Safari: quem já rezou
  // ou escreveu no navegador fica sabendo que o ícone pode começar sem isso.
  document.querySelector('[data-browser-progress]').hidden = !(Library.mornings.total() || Library.journal.days());

  // O que fazer antes, quando esta não é a tela de onde dá para instalar.
  function hint(name, on) { document.querySelector('[data-hint="' + name + '"]').hidden = !on; }
  hint('inapp', inApp);
  hint('wrong-ios', apple && !inApp && /CriOS|FxiOS|EdgiOS/i.test(agent));
  hint('desktop', !apple && !android);

  window.addEventListener('beforeinstallprompt', function (event) {
    event.preventDefault();
    offer = event;
    show(phone);
  });
  oneTap.querySelector('button').addEventListener('click', function () {
    if (!offer) return;
    offer.prompt();
    offer = null; // o navegador só aceita um pedido por aviso
    show(phone);
  });
  window.addEventListener('appinstalled', allSet);
  if (Library.install.installed()) allSet();
})();
