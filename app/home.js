/* Página inicial: o topo (imagem do momento e saudação) e a data de hoje, como na Library antiga. */
(function () {
  'use strict';

  var greetings = {
    welcome: ['Welcome', 'Everything you received is here, in one place.'],
    morning: ['Good morning', 'Begin the day with your Script.'],
    afternoon: ['Good afternoon', 'A quiet moment is waiting for you.'],
    evening: ['Good evening', 'Rest your heart here before the day ends.']
  };
  // A primeira visita no aparelho mostra "Welcome", enquanto o dia for o mesmo.
  var first = !Library.get('seen');
  var opened = Library.today();
  Library.set('seen', true);
  var moment;

  var picture = document.querySelector('[data-banner]');
  var hear = document.querySelector('[data-banner-hear]');

  function render() {
    var now = new Date();
    var hour = now.getHours();
    var next = first && Library.today() === opened ? 'welcome'
      : hour >= 5 && hour < 12 ? 'morning' : hour >= 12 && hour < 18 ? 'afternoon' : 'evening';
    if (next !== moment) picture.src = '/app/assets/art/jesus-' + next + '.webp';
    moment = next;
    document.querySelector('[data-greeting]').textContent = greetings[moment][0];
    document.querySelector('[data-greeting-line]').textContent = greetings[moment][1];
    document.querySelector('[data-today]').textContent = now.toLocaleDateString('en-US', {
      weekday: 'long', month: 'long', day: 'numeric'
    });
  }

  // O vídeo só é buscado quando a pessoa toca: toca uma vez, com som, e a imagem
  // volta. Se não der para tocar, o botão some de vez.
  hear.addEventListener('click', function () {
    var video = document.createElement('video');
    function failed() { video.remove(); }
    video.src = '/app/assets/video/jesus-' + moment + '.mp4';
    video.poster = picture.src;
    video.playsInline = true;
    video.className = 'absolute inset-0 h-full w-full object-cover';
    video.onended = function () { video.remove(); hear.hidden = false; };
    video.onerror = failed;
    hear.hidden = true;
    picture.after(video);
    video.play().catch(failed);
  });

  // A página pode ficar aberta de um dia para o outro (Library instalada no celular).
  Library.onShow(render);
})();
