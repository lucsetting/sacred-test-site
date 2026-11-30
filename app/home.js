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

  document.querySelector('[data-banner]').src = '/app/assets/art/jesus-' + moment + '.webp';
  document.querySelector('[data-greeting]').textContent = greeting[0];
  document.querySelector('[data-greeting-line]').textContent = greeting[1];
  document.querySelector('[data-today]').textContent = now.toLocaleDateString('en-US', {
    weekday: 'long', month: 'long', day: 'numeric'
  });
})();
