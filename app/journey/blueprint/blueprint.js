/* Página do caminho de 30 dias do Blueprint: o dia de hoje, marcar como feito
   e a lista dos 30 dias. A intenção e o capítulo de cada dia estão na própria
   lista da página; a regra dos dias feitos está em /app/assets/blueprint.js. */
(function () {
  'use strict';

  var blueprint = Library.blueprint;
  var CHECK = '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" class="h-5 w-5" aria-hidden="true"><path d="M20 6 9 17l-5-5"></path></svg>';

  function one(selector) { return document.querySelector(selector); }

  var today = one('[data-today]');
  var complete = one('[data-complete]');
  var doneToday = one('[data-done-today]');
  var tomorrow = one('[data-tomorrow]');
  var ahead = one('[data-ahead]');
  var aheadDay = one('[data-ahead-day]');
  var items = document.querySelectorAll('[data-day]');

  // O que ler em cada dia, como no calendário do próprio Blueprint: três dias
  // por capítulo, e o último dia fecha com a revisão dos 30 dias.
  function read(day) {
    var text = ['Opening + #1', '#2', '#3 + Chapter Seal'][(day - 1) % 3];
    return day === blueprint.total ? text + ' + your 30-day review' : text;
  }

  function render() {
    var done = blueprint.done();
    var day = blueprint.day();
    var marked = blueprint.doneToday();

    one('[data-progress]').textContent = done + ' of ' + blueprint.total + ' days';
    one('[data-progress-bar]').style.width = Math.max(3, Math.round(done / blueprint.total * 100)) + '%';

    Array.prototype.forEach.call(items, function (item, i) {
      var number = i + 1;
      var isDone = number <= done;
      var dot = item.firstElementChild;
      item.className = 'flex items-center gap-3 px-4 py-3' + (number === day ? ' bg-gold/10' : '');
      dot.className = 'step-dot' + (isDone ? ' done' : number === day ? '' : ' opacity-50');
      if (isDone) {
        dot.innerHTML = CHECK;
        dot.setAttribute('role', 'img');
        dot.setAttribute('aria-label', 'Day ' + number + ' done');
      } else {
        dot.textContent = number;
        dot.removeAttribute('role');
        dot.removeAttribute('aria-label');
      }
      dot.nextElementSibling.firstElementChild.className = 'block text-lg ' + (number === day ? 'text-white' : isDone ? 'text-ink' : 'text-ink/70');
    });

    // "Already further along?" oferece só os dias à frente do dia de hoje; o dia
    // já escolhido no seletor continua escolhido quando a página se redesenha.
    var chosen = Number(aheadDay.value);
    aheadDay.textContent = '';
    for (var later = (day || blueprint.total) + 1; later <= blueprint.total; later++) {
      aheadDay.appendChild(new Option('Day ' + later, later, false, later === chosen));
    }
    ahead.hidden = !aheadDay.options.length;

    // Depois do dia 30 fica só o caminho completo.
    one('[data-finished]').hidden = !!day;
    today.hidden = !day;
    if (!day) return;
    var lines = items[day - 1].lastElementChild.children;
    one('[data-today-title]').textContent = 'Day ' + day;
    one('[data-today-chapter]').textContent = lines[1].textContent;
    one('[data-today-intention]').textContent = '“' + lines[0].textContent + '”';
    one('[data-today-read]').textContent = read(day);
    complete.textContent = '✓ I completed Day ' + day;
    complete.hidden = marked;
    doneToday.hidden = !marked;
    doneToday.lastElementChild.textContent = 'Day ' + day + ' is done.';
    tomorrow.hidden = !marked;
    tomorrow.textContent = 'Day ' + (day + 1) + ' opens tomorrow morning.';
  }

  complete.addEventListener('click', function () {
    Library.chime('amen');
    blueprint.complete();
    render();
  });

  one('[data-ahead-go]').addEventListener('click', function () {
    blueprint.startAt(aheadDay.value);
    ahead.open = false;
    render();
  });

  render();
  // A página pode ficar aberta de um dia para o outro, ou voltar pelo botão de voltar.
  document.addEventListener('visibilitychange', render);
  window.addEventListener('pageshow', render);
})();
