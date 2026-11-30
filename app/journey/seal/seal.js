/* Página do Seal: antes de 7 Mornings, quantas já foram rezadas; depois, o Seal
   com o nome do comprador, para guardar como imagem ou imprimir. */
(function () {
  'use strict';

  var journey = Library.journey;
  var mornings = Library.mornings;
  var waiting = document.querySelector('[data-seal-waiting]');
  var lamps = waiting.querySelector('[data-seal-lamps]');
  var earned = document.querySelector('[data-seal]');
  var canvas = earned.querySelector('canvas');
  var save = earned.querySelector('[data-seal-save]');

  var TITLE = 'Seal of the 7 Mornings';
  var BODY = 'prayed the Divine Manifestation Script on seven mornings.';
  var IN_ROW = 'Seven mornings in a row';
  var VERSE = 'This is the day which the LORD hath made; we will rejoice and be glad in it.';
  var VERSE_REF = 'Psalm 118:24';

  // Quebra o texto em linhas que cabem em `width`.
  function lines(pen, text, width) {
    var out = [];
    var line = '';
    text.split(' ').forEach(function (word) {
      var longer = line ? line + ' ' + word : word;
      if (pen.measureText(longer).width > width && line) {
        out.push(line);
        line = word;
      } else {
        line = longer;
      }
    });
    if (line) out.push(line);
    return out;
  }

  // O desenho do Seal, igual ao da Library antiga (1080 x 1350).
  function paint(seal, serif, sans) {
    canvas.width = 1080;
    canvas.height = 1350;
    var pen = canvas.getContext('2d');
    if (!pen) return;

    var sky = pen.createLinearGradient(0, 0, 0, 1350);
    sky.addColorStop(0, '#131b45');
    sky.addColorStop(1, '#070a1a');
    pen.fillStyle = sky;
    pen.fillRect(0, 0, 1080, 1350);
    var halo = pen.createRadialGradient(540, 330, 20, 540, 330, 520);
    halo.addColorStop(0, 'rgba(244,220,154,0.42)');
    halo.addColorStop(1, 'rgba(244,220,154,0)');
    pen.fillStyle = halo;
    pen.fillRect(0, 0, 1080, 1350);
    pen.strokeStyle = '#e8c878';
    pen.lineWidth = 6;
    pen.strokeRect(42, 42, 996, 1266);
    pen.lineWidth = 2;
    pen.strokeRect(62, 62, 956, 1226);

    // as sete chamas, em arco
    for (var i = 0; i < 7; i++) {
      var angle = Math.PI * (1.18 + 0.64 * i / 6);
      var x = 540 + 300 * Math.cos(angle);
      var y = 470 + 300 * Math.sin(angle);
      var glow = pen.createRadialGradient(x, y, 2, x, y, 46);
      glow.addColorStop(0, 'rgba(255,246,208,0.95)');
      glow.addColorStop(0.35, 'rgba(248,207,98,0.7)');
      glow.addColorStop(1, 'rgba(248,207,98,0)');
      pen.fillStyle = glow;
      pen.beginPath();
      pen.arc(x, y, 46, 0, 2 * Math.PI);
      pen.fill();
      pen.fillStyle = '#fff6d0';
      pen.beginPath();
      pen.moveTo(x, y - 26);
      pen.bezierCurveTo(x + 15, y - 6, x + 15, y + 14, x, y + 16);
      pen.bezierCurveTo(x - 15, y + 14, x - 15, y - 6, x, y - 26);
      pen.fill();
    }

    pen.textAlign = 'center';
    pen.fillStyle = '#e8c878';
    pen.font = '600 34px ' + sans;
    pen.fillText('TIME TO FLOURISH'.split('').join(' '), 540, 330);
    pen.fillStyle = '#ffffff';
    pen.font = '700 78px ' + serif;
    lines(pen, TITLE, 860).forEach(function (line, n) { pen.fillText(line, 540, 440 + 90 * n); });

    // o nome, diminuindo a letra até caber
    pen.fillStyle = '#f4dc9a';
    var size = 112;
    pen.font = '700 ' + size + 'px ' + serif;
    while (pen.measureText(seal.name).width > 880 && size > 56) {
      size -= 6;
      pen.font = '700 ' + size + 'px ' + serif;
    }
    pen.fillText(seal.name, 540, 700);
    pen.strokeStyle = 'rgba(232,200,120,0.6)';
    pen.lineWidth = 2;
    pen.beginPath();
    pen.moveTo(320, 740);
    pen.lineTo(760, 740);
    pen.stroke();

    pen.fillStyle = '#f6f1e4';
    pen.font = '400 44px ' + sans;
    lines(pen, BODY, 820).forEach(function (line, n) { pen.fillText(line, 540, 820 + 60 * n); });
    var top = 960;
    if (seal.inRow) {
      pen.fillStyle = '#f4dc9a';
      pen.font = '700 44px ' + sans;
      pen.fillText('🔥 ' + IN_ROW, 540, top);
      top += 70;
    }
    pen.fillStyle = '#c2bca9';
    pen.font = '400 36px ' + sans;
    pen.fillText(seal.completed, 540, top);
    pen.fillStyle = '#f6f1e4';
    pen.font = 'italic 400 38px ' + serif;
    var verse = lines(pen, '“' + VERSE + '”', 840);
    verse.forEach(function (line, n) { pen.fillText(line, 540, 1130 + 52 * n); });
    pen.fillStyle = '#e8c878';
    pen.font = '600 34px ' + sans;
    pen.fillText(VERSE_REF, 540, 1130 + 52 * verse.length + 16);
  }

  function showSeal(date) {
    var day = date.split('-');
    var seal = {
      name: Library.name(),
      inRow: journey.sevenInARow(),
      completed: 'Completed on ' + new Date(day[0], day[1] - 1, day[2]).toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' })
    };
    // o desenho não tem texto de verdade: quem não vê a imagem ouve o que está escrito nela
    canvas.setAttribute('aria-label', TITLE + '. ' + seal.name + ' ' + BODY + ' ' + (seal.inRow ? IN_ROW + '. ' : '') + seal.completed + '.');

    var style = getComputedStyle(document.documentElement);
    var serif = (style.getPropertyValue('--font-serif-app') || 'Georgia') + ', Georgia, serif';
    var sans = (style.getPropertyValue('--font-sans-app') || 'system-ui') + ', system-ui, sans-serif';
    function done() {
      paint(seal, serif, sans);
      save.disabled = false;
    }
    // O desenho só usa uma fonte já carregada, e nada mais nesta página pede as fontes:
    // pede aqui e desenha quando chegarem (ou sem elas, se o aparelho não deixar).
    var written = TITLE + BODY + IN_ROW + seal.completed + VERSE_REF + seal.name;
    try {
      Promise.all([
        document.fonts.load('700 78px ' + serif, written),
        document.fonts.load('italic 400 38px ' + serif, VERSE),
        document.fonts.load('600 34px ' + sans, written)
      ]).then(done, done);
    } catch (e) {
      done();
    }
  }

  function render() {
    var date = journey.sealDate();
    waiting.hidden = !!date;
    earned.hidden = !date;
    if (date) return showSeal(date);
    var total = mornings.total();
    waiting.querySelector('[data-seal-prayed]').textContent = total + ' of 7 mornings prayed. Keep going: your name will be written on it.';
    lamps.textContent = '';
    lamps.appendChild(mornings.lamps(Math.min(total, 7), { next: true, size: 32 }));
  }

  // Guardar: no celular abre a folha de compartilhar (salvar nas fotos, mandar a
  // alguém); onde ela não existe, o aparelho baixa o arquivo.
  save.addEventListener('click', function () {
    Library.chime('tap');
    canvas.toBlob(function (blob) {
      if (!blob) return;
      var file = new File([blob], 'seal-7-mornings.png', { type: 'image/png' });
      function download() {
        var link = document.createElement('a');
        link.href = URL.createObjectURL(blob);
        link.download = file.name;
        link.click();
        setTimeout(function () { URL.revokeObjectURL(link.href); }, 4000);
      }
      try {
        if (navigator.canShare && navigator.canShare({ files: [file] })) {
          // quem fecha a folha de compartilhar desistiu: não baixa nada
          navigator.share({ files: [file] }).catch(function (error) {
            if (!error || error.name !== 'AbortError') download();
          });
          return;
        }
      } catch (e) {}
      download();
    }, 'image/png');
  });

  earned.querySelector('[data-seal-print]').addEventListener('click', function () { window.print(); });

  render();
  // A página pode ficar aberta de um dia para o outro, ou voltar pelo botão de voltar.
  document.addEventListener('visibilitychange', render);
  window.addEventListener('pageshow', render);
})();
