/* Showcases: o bloco de compra vem escondido no HTML e só aparece quando a lista
   de app/assets/checkout.js traz um link https:// para um botão da página.
   Carregado no fim da página, depois do checkout.js. */
(function () {
  'use strict';

  var links = (window.Library && Library.checkout) || {};

  // Só link https:// inteiro vale; qualquer outra coisa conta como entrada vazia.
  function linkFor(name) {
    var value = typeof links[name] === 'string' ? links[name].trim() : '';
    try { return new URL(value).protocol === 'https:' ? value : ''; } catch (e) { return ''; }
  }

  var sells = false;
  Array.prototype.forEach.call(document.querySelectorAll('a[data-checkout]'), function (button) {
    var link = linkFor(button.getAttribute('data-checkout'));
    if (!link) return;
    button.href = link;
    button.hidden = false;
    sells = true;
  });
  if (!sells) return;
  Array.prototype.forEach.call(document.querySelectorAll('[data-checkout-block]'), function (block) {
    block.hidden = false;
  });
})();
