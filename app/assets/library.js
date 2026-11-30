/* Estado da Library. Único lugar que toca o armazenamento do navegador:
   uma chave só, guardando um JSON. As páginas leem e gravam por window.Library.
   Carregado no <head>, antes de a página pintar. */
(function () {
  'use strict';

  var KEY = 'sacredtest:library:v1';
  var WELCOME = '/app/welcome/';
  var NAME_MAX = 40;

  // Sem armazenamento local (navegador que bloqueia dados do site), o estado
  // vive em window.name: dura enquanto a aba estiver aberta.
  function read() {
    var raw = null;
    try { raw = window.localStorage.getItem(KEY); } catch (e) {}
    if (raw === null && window.name.indexOf(KEY) === 0) raw = window.name.slice(KEY.length);
    try {
      var state = JSON.parse(raw);
      if (state && typeof state === 'object') return state;
    } catch (e) {}
    return {};
  }

  function write(state) {
    var raw = JSON.stringify(state);
    try { window.localStorage.setItem(KEY, raw); } catch (e) { window.name = KEY + raw; }
  }

  function cleanName(value) {
    return String(value == null ? '' : value).replace(/\s+/g, ' ').trim().slice(0, NAME_MAX);
  }

  function pad(n) { return (n < 10 ? '0' : '') + n; }

  var Library = {
    supportEmail: 'support@mail.newsmethod1.online',

    get: function (key, fallback) {
      var state = read();
      return Object.prototype.hasOwnProperty.call(state, key) ? state[key] : fallback;
    },

    set: function (key, value) {
      var state = read();
      state[key] = value;
      write(state);
    },

    name: function () { return cleanName(Library.get('name', '')); },

    // Grava o primeiro nome e o reescreve na página. Devolve o nome gravado,
    // ou '' (sem gravar) quando veio vazio.
    setName: function (value) {
      var name = cleanName(value);
      if (name) {
        Library.set('name', name);
        Library.fill();
      }
      return name;
    },

    // Data local de hoje, AAAA-MM-DD, calculada a cada chamada.
    today: function () {
      var now = new Date();
      return now.getFullYear() + '-' + pad(now.getMonth() + 1) + '-' + pad(now.getDate());
    },

    // Escreve o nome em [data-name] e o e-mail de suporte em [data-support],
    // sempre como texto. Roda sozinho ao carregar; chame de novo depois de
    // criar elementos marcados.
    fill: function (root) {
      var scope = root || document;
      var name = Library.name();
      Array.prototype.forEach.call(scope.querySelectorAll('[data-name]'), function (el) {
        el.textContent = name;
      });
      Array.prototype.forEach.call(scope.querySelectorAll('[data-support]'), function (el) {
        el.textContent = Library.supportEmail;
        if (el.tagName === 'A') el.href = 'mailto:' + Library.supportEmail;
      });
    }
  };

  window.Library = Library;

  var here = location.pathname.replace(/index\.html$/, '');
  if (!Library.name() && here !== WELCOME) {
    document.documentElement.style.display = 'none';
    location.replace(WELCOME + '?next=' + encodeURIComponent(location.pathname + location.search + location.hash));
    return;
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { Library.fill(); });
  } else {
    Library.fill();
  }
})();
