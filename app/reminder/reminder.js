/* Página do lembrete: entrega um evento de calendário (.ics) que se repete
   todo dia na hora escolhida. Nada de notificação nem de service worker. */
(function () {
  'use strict';

  var LIBRARY_URL = 'https://thesacredtest.com/app/';
  var select = document.querySelector('[data-reminder-hour]');
  var link = document.querySelector('[data-reminder-add]');
  var on = document.querySelector('[data-reminder-on]');
  var saved = document.querySelector('[data-reminder-saved]');

  function pad(n) { return (n < 10 ? '0' : '') + n; }

  // Texto de uma propriedade: \ ; , e quebra de linha levam escape (RFC 5545, 3.3.11).
  function text(value) {
    return value.replace(/[\\;,]/g, '\\$&').replace(/\n/g, '\\n');
  }

  // Linha de até 75 octetos em UTF-8; o resto continua na linha de baixo, depois
  // de um espaço (RFC 5545, 3.1). Conta letra por letra, para não cortar uma ao meio.
  function fold(line) {
    var out = '';
    var used = 0;
    Array.from(line).forEach(function (char) {
      var code = char.codePointAt(0);
      if (code >= 0xD800 && code <= 0xDFFF) return; // metade solta de um emoji cortado no nome
      var octets = code < 0x80 ? 1 : code < 0x800 ? 2 : code < 0x10000 ? 3 : 4;
      if (used + octets > 75) {
        out += '\r\n ';
        used = 1;
      }
      out += char;
      used += octets;
    });
    return out;
  }

  // O arquivo do evento (iCalendar). DTSTART e DTEND vão sem Z e sem fuso: é a
  // hora do relógio do aparelho, onde quer que o comprador esteja. O alarme toca
  // na hora do evento. Cada arquivo é um evento novo (UID próprio).
  function calendarFile(hour) {
    var now = new Date();
    var day = '' + now.getFullYear() + pad(now.getMonth() + 1) + pad(now.getDate());
    var stamp = now.toISOString().replace(/[-:]|\.\d+/g, '');
    var name = Library.name();
    var title = (name ? name + ', your' : 'Your') + ' candle is waiting';
    return [
      'BEGIN:VCALENDAR',
      'VERSION:2.0',
      'PRODID:-//The Sacred Test//My Blessings Library//EN',
      'CALSCALE:GREGORIAN',
      'METHOD:PUBLISH',
      'BEGIN:VEVENT',
      'UID:' + stamp + '-' + Math.random().toString(36).slice(2) + '@thesacredtest.com',
      'DTSTAMP:' + stamp,
      'DTSTART:' + day + 'T' + pad(hour) + '0000',
      'DTEND:' + day + 'T' + pad(hour) + '1500',
      'RRULE:FREQ=DAILY',
      'SUMMARY:' + text(title),
      'DESCRIPTION:' + text('Your Script takes a few quiet minutes.\nOpen your library: ' + LIBRARY_URL),
      'URL:' + LIBRARY_URL,
      'TRANSP:TRANSPARENT',
      'BEGIN:VALARM',
      'ACTION:DISPLAY',
      'DESCRIPTION:' + text(title),
      'TRIGGER:PT0S',
      'END:VALARM',
      'END:VEVENT',
      'END:VCALENDAR',
      ''
    ].map(fold).join('\r\n');
  }

  function refresh() {
    link.href = 'data:text/calendar;charset=utf-8,' + encodeURIComponent(calendarFile(Number(select.value)));
  }

  // O aviso diz a hora que foi para o calendário, não a que está só marcada no seletor.
  function showSaved() {
    on.hidden = Library.reminder.hour() === null;
    saved.textContent = Library.reminder.label();
  }

  if (Library.reminder.hour() !== null) select.value = Library.reminder.hour();
  select.addEventListener('change', refresh);
  link.addEventListener('click', function () {
    Library.reminder.setHour(Number(select.value));
    showSaved();
  });
  refresh();
  showSaved();
})();
