/* Journey: o que deriva das Mornings. Estação, planta, sequência de dias
   seguidos, "Seven in a row" e Seal. Não grava nada: só lê Library.mornings.
   Carregado depois do library.js e do mornings.js. Traz também o desenho da planta. */
(function () {
  'use strict';

  // Estações pelo total de Mornings, como na Library antiga.
  var SEASONS = [
    { name: 'Sowing', from: 0 },
    { name: 'Faithfulness', from: 7 },
    { name: 'Flourishing', from: 21 },
    { name: 'Harvest', from: 30 }
  ];
  // A planta tem seis desenhos: chão, semente (1ª Morning), broto (3ª) e um novo a cada estação.
  var PLANT_FROM = [0, 1, 3, 7, 21, 30];
  var SEAL_AT = 7;

  function count(total) { return total == null ? Library.mornings.total() : total; }

  // Posição do último degrau já alcançado com `total` Mornings.
  function reached(steps, total) {
    var index = 0;
    steps.forEach(function (from, i) { if (total >= from) index = i; });
    return index;
  }

  function dayNumber(date) {
    var parts = date.split('-');
    return Date.UTC(parts[0], parts[1] - 1, parts[2]) / 86400000;
  }

  // Dias seguidos: a maior sequência já feita e a que está viva agora.
  function runs() {
    var days = Library.mornings.list().map(dayNumber);
    var best = 0;
    var run = 0;
    days.forEach(function (day, i) {
      run = i && day === days[i - 1] + 1 ? run + 1 : 1;
      if (run > best) best = run;
    });
    // um dia inteiro sem Morning quebra a sequência; hoje ainda por rezar, não
    var alive = days.length && dayNumber(Library.today()) - days[days.length - 1] <= 1;
    return { best: best, current: alive ? run : 0 };
  }

  var GREEN = '#5fae72';
  var LEAF = '#8fd39b';
  var PETAL = '#f4dc9a';
  var GOLD = '#e8c878';
  var WOOD = '#b98b54';
  var plantCount = 0;

  function leaf(x, y, r, flip) {
    var d = flip
      ? 'M' + x + ' ' + y + ' q' + -r + ' ' + -(0.15 * r) + ' ' + -(1.15 * r) + ' ' + -(0.95 * r) + ' q' + 1.05 * r + ' ' + -(0.1 * r) + ' ' + 1.15 * r + ' ' + 0.95 * r + ' Z'
      : 'M' + x + ' ' + y + ' q' + r + ' ' + -(0.15 * r) + ' ' + 1.15 * r + ' ' + -(0.95 * r) + ' q' + -(1.05 * r) + ' ' + -(0.1 * r) + ' ' + -(1.15 * r) + ' ' + 0.95 * r + ' Z';
    return '<path d="' + d + '" fill="' + LEAF + '" stroke="' + GREEN + '" stroke-width="1"></path>';
  }

  // Os seis desenhos da planta, iguais aos da Library antiga.
  function drawing(stage) {
    if (stage === 0) return '<ellipse cx="80" cy="121" rx="10" ry="7" fill="none" stroke="' + GOLD + '" stroke-width="1.4" stroke-dasharray="3 3" transform="rotate(-18 80 121)"></ellipse>';
    if (stage === 1) {
      return '<ellipse cx="80" cy="120" rx="11" ry="8" fill="' + GOLD + '" stroke="#b8892e" stroke-width="1.2" transform="rotate(-18 80 120)"></ellipse>' +
        '<path d="M75 119 q5 -4 10 0" stroke="#fff6d0" stroke-width="1.3" fill="none" stroke-linecap="round"></path>' +
        '<path d="M82 113 q1 -7 6 -9" stroke="' + GREEN + '" stroke-width="2.4" fill="none" stroke-linecap="round"></path>';
    }
    if (stage === 2) {
      return '<path d="M80 126 q-3 -24 1 -52" stroke="' + GREEN + '" stroke-width="3.4" fill="none" stroke-linecap="round"></path>' +
        leaf(80, 108, 16) + leaf(79, 98, 15, true) + leaf(81, 86, 13) + leaf(80, 76, 12, true);
    }
    if (stage === 3) {
      return '<path d="M80 126 q-3 -30 1 -66" stroke="' + GREEN + '" stroke-width="3.6" fill="none" stroke-linecap="round"></path>' +
        leaf(80, 110, 17) + leaf(79, 98, 16, true) + leaf(81, 84, 13) +
        [0, 60, 120, 180, 240, 300].map(function (turn) {
          return '<ellipse cx="80" cy="44" rx="7.5" ry="13" fill="' + PETAL + '" stroke="' + GOLD + '" stroke-width="1" transform="rotate(' + turn + ' 80 56)"></ellipse>';
        }).join('') +
        '<circle cx="80" cy="56" r="7.5" fill="#e2a23a" stroke="#b8892e" stroke-width="1"></circle>';
    }
    return '<path d="M74 128 q5 -22 3 -46 h8 q-2 24 4 46 Z" fill="' + WOOD + '" stroke="#8a6238" stroke-width="1"></path>' +
      '<path d="M80 92 q-12 -8 -20 -6 M82 96 q12 -10 22 -8" stroke="' + WOOD + '" stroke-width="4" fill="none" stroke-linecap="round"></path>' +
      '<circle cx="56" cy="70" r="24" fill="' + GREEN + '"></circle><circle cx="104" cy="70" r="24" fill="' + GREEN + '"></circle>' +
      '<circle cx="80" cy="50" r="30" fill="' + LEAF + '"></circle><circle cx="62" cy="76" r="20" fill="' + LEAF + '"></circle><circle cx="98" cy="76" r="20" fill="' + LEAF + '"></circle>' +
      (stage === 5 ? [[62, 58], [84, 40], [100, 62], [74, 78], [106, 82], [52, 80], [90, 66]].map(function (fruit) {
        return '<circle cx="' + fruit[0] + '" cy="' + fruit[1] + '" r="5.5" fill="' + PETAL + '" stroke="#b8892e" stroke-width="1.2"></circle>';
      }).join('') : '');
  }

  // A planta no desenho `stage` (0 a 5). options: size (largura), fresh (cresce agora, com animação).
  function plantSvg(stage, options) {
    var o = options || {};
    var size = Number(o.size) || 150;
    var id = 'plant' + (++plantCount);
    var box = document.createElement('div');
    box.innerHTML = '<svg viewBox="0 0 160 160" width="' + size + '" height="' + size + '" aria-hidden="true" class="overflow-visible"><defs>' +
      '<radialGradient id="' + id + '-halo" cx="50%" cy="45%" r="50%"><stop offset="0%" stop-color="#f4dc9a" stop-opacity="0.38"></stop><stop offset="100%" stop-color="#f4dc9a" stop-opacity="0"></stop></radialGradient>' +
      '<linearGradient id="' + id + '-soil" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#6b4a2b"></stop><stop offset="100%" stop-color="#3b2815"></stop></linearGradient></defs>' +
      '<circle class="glow" cx="80" cy="78" r="74" fill="url(#' + id + '-halo)"></circle>' +
      '<path d="M22 132 q58 -26 116 0 q-10 14 -58 14 q-48 0 -58 -14 Z" fill="url(#' + id + '-soil)"></path>' +
      '<g class="' + (o.fresh ? 'plant-grow' : '') + '" style="transform-box:fill-box;transform-origin:50% 100%">' + drawing(stage) + '</g></svg>';
    return box.firstChild;
  }

  Library.journey = {
    seasons: SEASONS,

    // A estação com `total` Mornings (sem argumento, as de agora): { index, name,
    // from, next, left }. `next` é a estação seguinte ({ name, from }) ou null na
    // última; `left`, quantas Mornings faltam para ela.
    season: function (total) {
      var n = count(total);
      var index = reached(SEASONS.map(function (season) { return season.from; }), n);
      var next = SEASONS[index + 1] || null;
      return { index: index, name: SEASONS[index].name, from: SEASONS[index].from, next: next, left: next ? next.from - n : 0 };
    },

    // O desenho da planta (0 a 5) com `total` Mornings.
    plant: function (total) { return reached(PLANT_FROM, count(total)); },
    plantSvg: plantSvg,

    // Dias seguidos até hoje (ou até ontem, se hoje ainda não foi rezado).
    streak: function () { return runs().current; },
    // A maior sequência de dias seguidos já feita.
    best: function () { return runs().best; },
    // "Seven in a row": sete dias seguidos, alguma vez. Não se perde depois.
    sevenInARow: function () { return runs().best >= 7; },

    // O Seal sai com 7 Mornings no total: a data (AAAA-MM-DD) da sétima, ou null antes disso.
    sealDate: function () { return Library.mornings.list()[SEAL_AT - 1] || null; }
  };
})();
