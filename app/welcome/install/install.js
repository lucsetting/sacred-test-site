/* Instalar no celular: as abas iPhone e Android e o que muda em cada aparelho. */
(function () {
  'use strict';

  var each = function (selector, fn) {
    Array.prototype.forEach.call(document.querySelectorAll(selector), fn);
  };

  function show(phone) {
    each('[role="tab"]', function (tab) {
      var on = tab.getAttribute('data-phone') === phone;
      tab.setAttribute('aria-selected', on);
      tab.classList.toggle('bg-gold', on);
      tab.classList.toggle('text-[#1b1403]', on);
      tab.classList.toggle('text-gold-strong', !on);
    });
    each('[data-steps]', function (steps) {
      steps.hidden = steps.getAttribute('data-steps') !== phone;
    });
  }

  // "Done", "Skip for now" e "Open my library" seguem para onde o comprador ia.
  each('[data-next]', function (link) { link.setAttribute('href', Library.install.next()); });

  each('[role="tab"]', function (tab) {
    tab.addEventListener('click', function () { show(tab.getAttribute('data-phone')); });
  });
  show(/android/i.test(navigator.userAgent) ? 'android' : 'iphone');
})();
