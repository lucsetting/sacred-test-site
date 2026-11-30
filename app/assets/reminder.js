/* Lembrete da manhã: a hora que o comprador escolheu. Usado pela página do
   lembrete e pela Journey. Carregue depois do library.js. */
(function () {
  'use strict';

  // Das 4 da manhã às 10 da noite, como no seletor da Library antiga.
  function valid(hour) { return Number.isInteger(hour) && hour >= 4 && hour <= 22; }

  Library.reminder = {
    // Hora escolhida (4 a 22), ou null enquanto o comprador não pôs o lembrete.
    hour: function () {
      var hour = Library.get('reminder', null);
      return valid(hour) ? hour : null;
    },

    setHour: function (hour) {
      if (valid(hour)) Library.set('reminder', hour);
    },

    // "7:00 AM". Sem argumento, a hora escolhida; '' enquanto não há lembrete.
    label: function (hour) {
      if (hour === undefined) hour = Library.reminder.hour();
      return valid(hour) ? (hour % 12 || 12) + ':00 ' + (hour < 12 ? 'AM' : 'PM') : '';
    }
  };
})();
