/* Journal: as linhas que o comprador escreve, uma entrada por data local.
   Carregue depois do library.js. Usado pela página do Journal, pelo cartão
   "Today" da página inicial e pela Journey. */
(function () {
  'use strict';

  var FIELDS = ['thankful', 'sentence', 'step', 'evening'];

  function all() {
    var saved = Library.get('journal', {});
    return saved && typeof saved === 'object' ? saved : {};
  }

  function lines(source) {
    var entry = {};
    FIELDS.forEach(function (field) {
      entry[field] = String((source && source[field]) || '').trim();
    });
    return entry;
  }

  function threeLines(entry) {
    return !!(entry.thankful && entry.sentence && entry.step);
  }

  Library.journal = {
    // A entrada de uma data (sem argumento, hoje), sempre com os quatro campos.
    entry: function (date) {
      return lines(all()[date || Library.today()]);
    },

    // Grava a entrada de hoje. Devolve 'empty' (nada escrito, nada gravado),
    // 'step' (as três linhas da manhã ficaram completas agora) ou 'saved'.
    save: function (written) {
      var entry = lines(written);
      if (!FIELDS.some(function (field) { return entry[field]; })) return 'empty';
      var journal = all();
      var today = Library.today();
      var hadThree = threeLines(lines(journal[today]));
      journal[today] = entry;
      Library.set('journal', journal);
      return threeLines(entry) && !hadThree ? 'step' : 'saved';
    },

    // As três linhas da manhã de hoje estão escritas (passo 2 do cartão "Today").
    stepDone: function () {
      return threeLines(Library.journal.entry());
    },

    // Quantos dias têm entrada, contando hoje (a Journey mostra "N days written").
    days: function () {
      return Object.keys(all()).length;
    },

    // Os dias escritos que não são hoje, do mais recente ao mais antigo:
    // [{ date: 'AAAA-MM-DD', thankful, sentence, step, evening }].
    past: function () {
      var journal = all();
      var today = Library.today();
      return Object.keys(journal).filter(function (date) {
        return date !== today;
      }).sort().reverse().map(function (date) {
        var day = lines(journal[date]);
        day.date = date;
        return day;
      });
    }
  };
})();
