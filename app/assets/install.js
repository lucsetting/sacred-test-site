/* Instalar a Library no celular: o que as boas-vindas e a página de instalar dividem.
   Carregado depois do library.js. */
(function () {
  'use strict';

  Library.install = {
    // A Library foi aberta pelo ícone da tela inicial?
    installed: function () {
      return window.matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
    },

    // Para onde o comprador ia (?next=). Só para dentro da Library; qualquer outro destino vira /app/.
    next: function () {
      var next = new URLSearchParams(location.search).get('next') || '';
      if (next.indexOf('/app/') !== 0 || /\/\/|\\/.test(next)) return '/app/';
      var url = new URL(next, location.origin);
      if (url.origin !== location.origin || url.pathname.indexOf('/app/') !== 0) return '/app/';
      if (url.pathname.replace(/index\.html$/, '') === '/app/welcome/') return '/app/';
      return url.pathname + url.search + url.hash;
    }
  };
})();
