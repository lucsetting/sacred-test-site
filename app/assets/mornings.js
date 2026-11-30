/* Mornings: os dias em que o comprador rezou o Script e tocou em Amen.
   Ficam na chave `mornings` do estado: a lista das datas AAAA-MM-DD, em ordem.
   Carregado depois do library.js. Traz também o desenho da vela. */
(function () {
  'use strict';

  function list() {
    var saved = Library.get('mornings', []);
    if (!Array.isArray(saved)) return [];
    return saved.filter(function (date, i) {
      return /^\d{4}-\d{2}-\d{2}$/.test(date) && saved.indexOf(date) === i;
    }).sort();
  }

  // As cores da vela acesa. Cada vela leva as suas, com um nome só dela: uma cor
  // buscada em outra vela some quando essa outra está escondida na página.
  var lampCount = 0;
  var COLORS = '<defs>' +
    '<radialGradient id="ID-glow" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#ffe9a8" stop-opacity="0.85"></stop><stop offset="55%" stop-color="#f4c95a" stop-opacity="0.28"></stop><stop offset="100%" stop-color="#f4c95a" stop-opacity="0"></stop></radialGradient>' +
    '<linearGradient id="ID-flame" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#fff6d0"></stop><stop offset="45%" stop-color="#f8cf62"></stop><stop offset="100%" stop-color="#e2841c"></stop></linearGradient>' +
    '<linearGradient id="ID-wax" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#d6c49a"></stop><stop offset="45%" stop-color="#fbf5e3"></stop><stop offset="100%" stop-color="#cdb98a"></stop></linearGradient>' +
    '</defs>';

  // Uma vela, igual à da Library antiga. options: lit (acesa), fresh (acende
  // agora, com animação), next (a próxima, com o anel pontilhado), size (largura).
  function lamp(options) {
    var o = options || {};
    var lit = !!o.lit;
    var size = Number(o.size) || 40;
    var id = 'lamp' + (++lampCount);
    var box = document.createElement('div');
    box.innerHTML = '<svg viewBox="0 0 40 66" width="' + size + '" height="' + (66 * size / 40) + '" aria-hidden="true" class="' + (o.fresh ? 'lamp-new' : '') + ' overflow-visible">' +
      (lit ? COLORS.replace(/ID/g, id) : '') +
      (lit ? '<circle class="lamp-glow" cx="20" cy="17" r="19" fill="url(#' + id + '-glow)"></circle>' : '') +
      (o.next && !lit ? '<circle class="lamp-next" cx="20" cy="18" r="9" fill="none" stroke="#f4dc9a" stroke-width="1.5" stroke-dasharray="3 3"></circle>' : '') +
      (lit ? '<g class="lamp-flame"><path d="M20 3 C26 11 28.5 16 28.5 20.5 a8.5 8.5 0 0 1 -17 0 C11.5 16 14 11 20 3 Z" fill="url(#' + id + '-flame)"></path><path d="M20 13 C23 17 24 19.5 24 21.5 a4 4 0 0 1 -8 0 C16 19.5 17 17 20 13 Z" fill="#fffbe9"></path></g>' : '') +
      '<path d="M20 26 v5" stroke="' + (lit ? '#3a2a10' : 'rgba(232,200,120,0.5)') + '" stroke-width="1.6" stroke-linecap="round"></path>' +
      '<rect x="11.5" y="30" width="17" height="28" rx="3" fill="' + (lit ? 'url(#' + id + '-wax)' : 'rgba(255,255,255,0.07)') + '" stroke="' + (lit ? 'none' : 'rgba(232,200,120,0.38)') + '" stroke-width="1.2"></rect>' +
      '<rect x="7" y="58" width="26" height="5" rx="2.5" fill="' + (lit ? '#b8892e' : 'rgba(232,200,120,0.3)') + '"></rect>' +
      '</svg>';
    return box.firstChild;
  }

  // A fileira das sete velas, com `lit` acesas. options: fresh (número da vela
  // que acende agora), next (anel na primeira apagada), size.
  function lamps(lit, options) {
    var o = options || {};
    var row = document.createElement('div');
    row.className = 'flex items-end justify-between';
    row.setAttribute('role', 'img');
    row.setAttribute('aria-label', lit + ' / 7');
    for (var i = 0; i < 7; i++) {
      row.appendChild(lamp({ lit: i < lit, fresh: o.fresh === i + 1, next: !!o.next && i === lit, size: o.size || 38 }));
    }
    return row;
  }

  Library.mornings = {
    list: list,

    total: function () { return list().length; },

    prayedToday: function () { return list().indexOf(Library.today()) !== -1; },

    // Registra a Morning de hoje, uma só por dia do calendário (hora local).
    // Devolve { isNew, total, date }; quando é nova, avisa quem estiver ouvindo.
    pray: function () {
      var today = Library.today();
      var dates = list();
      var isNew = dates.indexOf(today) === -1;
      if (isNew) {
        dates.push(today);
        Library.set('mornings', dates.sort());
      }
      var morning = { isNew: isNew, total: dates.length, date: today };
      if (isNew) document.dispatchEvent(new CustomEvent('library:morning', { detail: morning }));
      return morning;
    },

    lamp: lamp,
    lamps: lamps
  };
})();
