/* Estado da Library. Único lugar que toca o armazenamento do navegador:
   uma chave só, guardando um JSON. As páginas leem e gravam por window.Library.
   Carregado no <head>, antes de a página pintar. */
(function () {
  'use strict';

  var KEY = 'sacredtest:library:v1';
  var WELCOME = '/app/welcome/';
  var NAME_MAX = 40;

  // Journal, pedido da Seed de volta, linhas escritas nos produtos e nomes do Family Blessing:
  // o que o comprador escreve nunca vai para a reserva.
  var PRIVATE = ['journal', 'refund', 'notes', 'family'];

  // O armazenamento local do aparelho, ou null quando o navegador o recusa
  // (tocar nele lança erro, ou nem a primeira gravação entra).
  var store = null;
  try {
    store = window.localStorage;
    if (store.getItem(KEY) === null) {
      store.setItem(KEY + ':probe', '1');
      store.removeItem(KEY + ':probe');
    }
  } catch (e) {
    store = null;
  }

  // Sem armazenamento, o estado vive numa reserva enquanto a aba estiver aberta:
  // window.name, que o próximo site aberto na aba consegue ler, e por isso as
  // chaves PRIVATE ficam só na memória desta página. Com armazenamento, a
  // reserva nunca é lida: outro site pode ter escrito nela antes de mandar o
  // comprador para cá.
  var memory = {};

  function parse(raw) {
    try {
      var state = JSON.parse(raw);
      if (state && typeof state === 'object' && !Array.isArray(state)) return state;
    } catch (e) {}
    return {};
  }

  function read() {
    if (store) {
      try { return parse(store.getItem(KEY)); } catch (e) { return {}; }
    }
    var state = window.name.indexOf(KEY) === 0 ? parse(window.name.slice(KEY.length)) : {};
    PRIVATE.forEach(function (key) {
      delete state[key];
      if (Object.prototype.hasOwnProperty.call(memory, key)) state[key] = memory[key];
    });
    return state;
  }

  // Devolve true só quando o aparelho guardou de verdade.
  function write(state) {
    if (store) {
      try {
        store.setItem(KEY, JSON.stringify(state));
        return true;
      } catch (e) {
        return false;
      }
    }
    var open = {};
    Object.keys(state).forEach(function (key) {
      if (PRIVATE.indexOf(key) < 0) open[key] = state[key];
      else memory[key] = state[key];
    });
    window.name = KEY + JSON.stringify(open);
    return false;
  }

  // Um e-mail nunca vale como nome: quem digitou o e-mail na caixa do nome ganha a pergunta de novo.
  function cleanName(value) {
    var name = String(value == null ? '' : value).replace(/\s+/g, ' ').trim().slice(0, NAME_MAX);
    return name.indexOf('@') < 0 ? name : '';
  }

  // Qualquer e-mail entra (dono, 04/12/2026: a compra ainda não é conferida): basta texto, @, texto.
  function cleanEmail(value) {
    var email = String(value == null ? '' : value).trim().toLowerCase();
    return /^[^\s@<>"']+@[^\s@<>"']+$/.test(email) && email.length <= 120 ? email : '';
  }

  function pad(n) { return (n < 10 ? '0' : '') + n; }

  var Library = {
    supportEmail: 'support@mail.newsmethod1.online',

    get: function (key, fallback) {
      var state = read();
      return Object.prototype.hasOwnProperty.call(state, key) ? state[key] : fallback;
    },

    // Grava e devolve se o aparelho guardou. false: o valor some ao fechar a
    // aba (ou a página, para Journal e pedido), e a página avisa o comprador.
    set: function (key, value) {
      var state = read();
      state[key] = value;
      return write(state);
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

    email: function () { return cleanEmail(Library.get('email', '')); },

    // Grava o e-mail e devolve o que gravou, ou '' (sem gravar) quando não é um e-mail.
    // Cada e-mail é uma conta: e-mail novo neste aparelho começa vazio (nome, Mornings,
    // Journal, produtos), e a conta que sai fica guardada em KEY:<e-mail> até o e-mail
    // dela entrar de novo. Instalar o app é do aparelho e passa de uma conta para a outra.
    setEmail: function (value) {
      var email = cleanEmail(value);
      if (!email) return '';
      var state = read();
      var current = cleanEmail(state.email);
      if (current && current !== email) {
        var next = {};
        if (store) {
          try {
            store.setItem(KEY + ':' + current, JSON.stringify(state));
            var saved = store.getItem(KEY + ':' + email);
            if (saved !== null) next = parse(saved);
            store.removeItem(KEY + ':' + email);
          } catch (e) {
            return '';   // sem guardar a conta que sai, não troca: nada dela se perde
          }
        }
        memory = {};
        if (state.install) next.install = state.install;
        state = next;
      }
      state.email = email;
      write(state);
      return email;
    },

    // Data local de hoje, AAAA-MM-DD, calculada a cada chamada.
    today: function () {
      var now = new Date();
      return now.getFullYear() + '-' + pad(now.getMonth() + 1) + '-' + pad(now.getDate());
    },

    // Imagem do topo da página inicial: 'welcome' na primeira visita, senão a hora do dia.
    moment: function (first) {
      var hour = new Date().getHours();
      return first ? 'welcome' : hour >= 5 && hour < 12 ? 'morning' : hour >= 12 && hour < 18 ? 'afternoon' : 'evening';
    },

    // 'AAAA-MM-DD' -> Date desse dia, na hora local do aparelho.
    date: function (ymd) {
      var parts = String(ymd).split('-');
      return new Date(parts[0], parts[1] - 1, parts[2]);
    },

    // Desenha agora e de novo sempre que a página volta a aparecer: a aba volta
    // para a frente, o botão de voltar do navegador traz a página guardada, ou
    // a Library ficou aberta de um dia para o outro.
    onShow: function (draw) {
      draw();
      document.addEventListener('visibilitychange', function () { if (!document.hidden) draw(); });
      window.addEventListener('pageshow', function () { draw(); });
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
