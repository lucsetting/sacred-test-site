/* Blueprint: o caminho de 30 dias. Os dias são feitos em ordem, um por dia do
   calendário (hora local do aparelho). Fica na chave `blueprint` do estado:
   { done: quantos dias feitos, last: a data AAAA-MM-DD em que o último foi marcado }.
   Carregado depois do library.js. Usado pela página do caminho e pela Journey. */
(function () {
  'use strict';

  var TOTAL = 30;

  function saved() {
    var state = Library.get('blueprint', {}) || {};
    var done = Math.floor(Number(state.done)) || 0;
    return { done: Math.min(Math.max(done, 0), TOTAL), last: state.last };
  }

  // O dia marcado hoje continua sendo o "dia de hoje" até a manhã seguinte.
  function markedToday(state) {
    return state.done > 0 && state.last === Library.today();
  }

  Library.blueprint = {
    total: TOTAL,

    // Quantos dias do caminho estão feitos (a Journey mostra "N of 30 days").
    done: function () { return saved().done; },

    // O dia de hoje do caminho, de 1 a 30: o primeiro ainda não feito ou, no dia
    // em que um foi marcado, esse mesmo. Devolve null com o caminho completo.
    day: function () {
      var state = saved();
      if (state.done >= TOTAL) return null;
      return markedToday(state) ? state.done : state.done + 1;
    },

    // O dia de hoje já foi marcado como feito: o seguinte abre amanhã.
    doneToday: function () {
      var state = saved();
      return state.done < TOTAL && markedToday(state);
    },

    // Marca o dia de hoje como feito. Sem efeito se ele já foi marcado hoje
    // ou se o caminho está completo.
    complete: function () {
      var state = saved();
      if (state.done >= TOTAL || markedToday(state)) return;
      Library.set('blueprint', { done: state.done + 1, last: Library.today() });
    },

    // "Already further along?": o comprador diz em que dia está. Os dias antes
    // dele ficam feitos e ele abre hoje. Só anda para a frente: nada é desmarcado.
    startAt: function (day) {
      var chosen = Math.floor(Number(day));
      if (!(chosen > saved().done && chosen <= TOTAL)) return;
      Library.set('blueprint', { done: chosen - 1 });
    }
  };
})();
