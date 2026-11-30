/* Página inicial: o topo (imagem do momento e saudação) e a data de hoje, como na Library antiga. */
(function () {
  'use strict';

  var greetings = {
    welcome: ['Welcome', 'Everything you received is here, in one place.'],
    morning: ['Good morning', 'Begin the day with your Script.'],
    afternoon: ['Good afternoon', 'A quiet moment is waiting for you.'],
    evening: ['Good evening', 'Rest your heart here before the day ends.']
  };
  var now = new Date();
  var hour = now.getHours();
  var moment = hour >= 5 && hour < 12 ? 'morning' : hour >= 12 && hour < 18 ? 'afternoon' : 'evening';
  if (!Library.get('seen')) moment = 'welcome';
  Library.set('seen', true);
  var greeting = greetings[moment];

  var picture = document.querySelector('[data-banner]');
  var hear = document.querySelector('[data-banner-hear]');
  picture.src = '/app/assets/art/jesus-' + moment + '.webp';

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

  document.querySelector('[data-greeting]').textContent = greeting[0];
  document.querySelector('[data-greeting-line]').textContent = greeting[1];
  document.querySelector('[data-today]').textContent = now.toLocaleDateString('en-US', {
    weekday: 'long', month: 'long', day: 'numeric'
  });
})();
