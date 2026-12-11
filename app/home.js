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
    var next = Library.moment(first && Library.today() === opened);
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

  // "Your name", no rodapé: corrige o primeiro nome (ex.: erro de digitação no funil), com as regras de
  // Library.setName. Vai para a Conta e vale em todos os Scripts, em qualquer aparelho (ticket 30).
  document.addEventListener('submit', function (event) {
    var form = event.target.closest('[data-your-name]');
    if (!form) return;
    event.preventDefault();
    var field = form.elements['first-name'];
    var saved = Library.setName(field.value);
    if (saved) field.value = saved;
    var status = form.querySelector('[role="status"]');
    status.textContent = saved ? 'Saved.' : 'Write your first name.';
    status.hidden = false;
  });
  document.addEventListener('input', function (event) {
    var form = event.target.closest('[data-your-name]');
    if (form) form.querySelector('[role="status"]').hidden = true;
  });

  // "Sign out", no rodapé (que vem depois deste script). Sem internet e com mudança que ainda não
  // subiu para a Conta, não sai: avisa, para nada se perder.
  document.addEventListener('click', function (event) {
    var button = event.target.closest('[data-sign-out]');
    if (!button) return;
    button.disabled = true;
    Library.signOut().then(function (out) {
      if (out) return location.replace('/app/welcome/');
      button.disabled = false;
      var warning = document.querySelector('[data-sign-out-error]');
      warning.textContent = 'You are offline, and your latest changes are only on this phone. ' +
        'Connect to the internet and tap Sign out again.';
      warning.hidden = false;
    });
  });
})();
