/* Boas-vindas: pede o primeiro nome e volta para a página que foi aberta. */
(function () {
  'use strict';

  var form = document.querySelector('form');
  var input = form.elements['first-name'];
  input.value = Library.name();

  // Só volta para dentro da Library; qualquer outro destino vira /app/.
  function destination() {
    var next = new URLSearchParams(location.search).get('next') || '';
    if (next.indexOf('/app/') !== 0 || /\/\/|\\/.test(next)) return '/app/';
    var url = new URL(next, location.origin);
    if (url.origin !== location.origin || url.pathname.indexOf('/app/') !== 0) return '/app/';
    if (url.pathname.replace(/index\.html$/, '') === '/app/welcome/') return '/app/';
    return url.pathname + url.search + url.hash;
  }

  form.addEventListener('submit', function (event) {
    event.preventDefault();
    if (!Library.setName(input.value)) {
      input.value = '';
      input.focus();
      return;
    }
    location.replace(destination());
  });
})();
