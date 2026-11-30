/* Promises: um versículo da Bíblia King James por Morning, guardado no álbum de 40.
   A N-ésima Morning revela a N-ésima Promise: nada é gravado aqui, tudo sai do
   total de Mornings (Library.mornings). Carregado depois do library.js, junto do
   mornings.js. Na página do Script, preenche também o lugar da Promise na celebração. */
(function () {
  'use strict';

  // Referência e texto, na ordem em que são reveladas. Texto conferido palavra por
  // palavra com a King James do Project Gutenberg (tests/library/test_promises.py):
  // mudou uma letra aqui, rode a conferência de novo. As sete primeiras acompanham
  // as falas da celebração; a 21ª e a 30ª abrem as estações Flourishing e Harvest.
  var PROMISES = [
    ['Matthew 11:28', 'Come unto me, all ye that labour and are heavy laden, and I will give you rest.'],
    ['Lamentations 3:22–23', 'It is of the LORD’s mercies that we are not consumed, because his compassions fail not. They are new every morning: great is thy faithfulness.'],
    ['Galatians 6:9', 'And let us not be weary in well doing: for in due season we shall reap, if we faint not.'],
    ['Jeremiah 29:12', 'Then shall ye call upon me, and ye shall go and pray unto me, and I will hearken unto you.'],
    ['Psalm 23:1', 'The LORD is my shepherd; I shall not want.'],
    ['James 4:8', 'Draw nigh to God, and he will draw nigh to you.'],
    ['Isaiah 40:31', 'But they that wait upon the LORD shall renew their strength; they shall mount up with wings as eagles; they shall run, and not be weary; and they shall walk, and not faint.'],
    ['Proverbs 3:5–6', 'Trust in the LORD with all thine heart; and lean not unto thine own understanding. In all thy ways acknowledge him, and he shall direct thy paths.'],
    ['John 14:27', 'Peace I leave with you, my peace I give unto you: not as the world giveth, give I unto you. Let not your heart be troubled, neither let it be afraid.'],
    ['Isaiah 41:10', 'Fear thou not; for I am with thee: be not dismayed; for I am thy God: I will strengthen thee; yea, I will help thee; yea, I will uphold thee with the right hand of my righteousness.'],
    ['Philippians 4:13', 'I can do all things through Christ which strengtheneth me.'],
    ['Psalm 46:1', 'God is our refuge and strength, a very present help in trouble.'],
    ['Matthew 6:33', 'But seek ye first the kingdom of God, and his righteousness; and all these things shall be added unto you.'],
    ['Joshua 1:9', 'Have not I commanded thee? Be strong and of a good courage; be not afraid, neither be thou dismayed: for the LORD thy God is with thee whithersoever thou goest.'],
    ['1 Peter 5:7', 'Casting all your care upon him; for he careth for you.'],
    ['Psalm 37:5', 'Commit thy way unto the LORD; trust also in him; and he shall bring it to pass.'],
    ['Romans 8:28', 'And we know that all things work together for good to them that love God, to them who are the called according to his purpose.'],
    ['Isaiah 26:3', 'Thou wilt keep him in perfect peace, whose mind is stayed on thee: because he trusteth in thee.'],
    ['2 Corinthians 12:9', 'My grace is sufficient for thee: for my strength is made perfect in weakness.'],
    ['Psalm 32:8', 'I will instruct thee and teach thee in the way which thou shalt go: I will guide thee with mine eye.'],
    ['Psalm 92:12', 'The righteous shall flourish like the palm tree: he shall grow like a cedar in Lebanon.'],
    ['John 10:10', 'I am come that they might have life, and that they might have it more abundantly.'],
    ['Psalm 119:105', 'Thy word is a lamp unto my feet, and a light unto my path.'],
    ['Hebrews 13:5', 'I will never leave thee, nor forsake thee.'],
    ['Isaiah 43:1', 'Fear not: for I have redeemed thee, I have called thee by thy name; thou art mine.'],
    ['Philippians 4:7', 'And the peace of God, which passeth all understanding, shall keep your hearts and minds through Christ Jesus.'],
    ['Psalm 121:8', 'The LORD shall preserve thy going out and thy coming in from this time forth, and even for evermore.'],
    ['Matthew 7:7–8', 'Ask, and it shall be given you; seek, and ye shall find; knock, and it shall be opened unto you: For every one that asketh receiveth; and he that seeketh findeth; and to him that knocketh it shall be opened.'],
    ['Deuteronomy 31:8', 'And the LORD, he it is that doth go before thee; he will be with thee, he will not fail thee, neither forsake thee: fear not, neither be dismayed.'],
    ['Psalm 126:5', 'They that sow in tears shall reap in joy.'],
    ['Romans 15:13', 'Now the God of hope fill you with all joy and peace in believing, that ye may abound in hope, through the power of the Holy Ghost.'],
    ['Psalm 30:5', 'For his anger endureth but a moment; in his favour is life: weeping may endure for a night, but joy cometh in the morning.'],
    ['2 Timothy 1:7', 'For God hath not given us the spirit of fear; but of power, and of love, and of a sound mind.'],
    ['Isaiah 54:13', 'And all thy children shall be taught of the LORD; and great shall be the peace of thy children.'],
    ['Luke 1:37', 'For with God nothing shall be impossible.'],
    ['Zephaniah 3:17', 'The LORD thy God in the midst of thee is mighty; he will save, he will rejoice over thee with joy; he will rest in his love, he will joy over thee with singing.'],
    ['1 John 1:9', 'If we confess our sins, he is faithful and just to forgive us our sins, and to cleanse us from all unrighteousness.'],
    ['John 16:33', 'These things I have spoken unto you, that in me ye might have peace. In the world ye shall have tribulation: but be of good cheer; I have overcome the world.'],
    ['Psalm 23:6', 'Surely goodness and mercy shall follow me all the days of my life: and I will dwell in the house of the LORD for ever.'],
    ['2 Corinthians 1:20', 'For all the promises of God in him are yea, and in him Amen, unto the glory of God by us.']
  ];

  // A Promise da N-ésima Morning: { number, ref, text }. Fora de 1 a 40, null.
  function of(number) {
    var promise = PROMISES[number - 1];
    return promise ? { number: number, ref: promise[0], text: promise[1] } : null;
  }

  Library.promises = {
    total: PROMISES.length,

    // Quantas já foram reveladas: uma por Morning, até as 40.
    revealed: function () { return Math.min(Library.mornings.total(), PROMISES.length); },

    of: of
  };

  function span(className, text) {
    var el = document.createElement('span');
    el.className = className;
    el.textContent = text || '';
    return el;
  }

  // Celebração do Amen (página do Script): a carta fechada que o comprador toca
  // para ler a Promise de hoje, igual à da Library antiga. Depois da 40ª não há carta.
  document.addEventListener('library:morning', function (event) {
    var place = document.querySelector('[data-celebration-promise]');
    if (!place) return;
    place.textContent = '';
    var promise = of(event.detail.total);
    if (!promise) return;

    var card = document.createElement('button');
    var closed = span('flex flex-col items-center gap-2');
    var envelope = span('text-4xl', '✉️');
    envelope.setAttribute('aria-hidden', 'true');
    closed.appendChild(envelope);
    closed.appendChild(span('text-xl font-bold text-gold-strong', 'Tap to open today\'s promise'));
    card.type = 'button';
    card.className = 'rise mt-6 w-full rounded-[1.4rem] border px-5 py-6 text-center promise-closed border-gold bg-gold/15';
    card.style.animationDelay = '1.5s';
    card.setAttribute('aria-expanded', 'false');
    card.appendChild(closed);

    card.addEventListener('click', function () {
      if (card.getAttribute('aria-expanded') === 'true') return;
      var open = span('pop block');
      open.appendChild(span('block text-base font-semibold uppercase tracking-[0.14em] text-gold', 'Today\'s promise'));
      open.appendChild(span('mt-3 block font-serif text-[1.35rem] leading-snug text-white', '“' + promise.text + '”'));
      open.appendChild(span('mt-3 block text-lg font-semibold text-gold-strong', promise.ref));
      open.appendChild(span('mt-3 block text-base text-muted', 'Kept in your album of promises.'));
      // sem a entrada atrasada da celebração: a Promise aparece no toque
      card.className = 'mt-6 w-full rounded-[1.4rem] border px-5 py-6 text-center border-gold/70 bg-[#131a3d]';
      card.style.animationDelay = '';
      card.setAttribute('aria-expanded', 'true');
      card.replaceChild(open, closed);
      if (Library.chime) Library.chime('tap');
    });

    place.appendChild(card);
  });
})();
