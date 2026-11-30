/* Pedido da Seed de volta. Percorre as perguntas de flow.js (Library.refundFlow),
   guarda as respostas no aparelho (chave "refund") e, no fim, monta o e-mail
   para o suporte. Nada vai a servidor. */
(function () {
  'use strict';

  var flow = Library.refundFlow;
  var root = document.querySelector('[data-refund]');
  var unsaved = document.querySelector('[data-refund-unsaved]'); // o aviso de que o aparelho não guardou

  // Decisões que viram e-mail para o suporte; "keep" e "wait" não enviam nada.
  var SENDS = { refund: 'Refund request', help: 'Help request' };
  var EMAIL = /^[^\s@]+@[^\s@]+\.[a-z]{2,}$/i;
  // Link mailto: comprido é cortado por alguns aplicativos de e-mail. O link
  // inteiro fica abaixo disto; o texto completo fica na tela, para copiar.
  var MAILTO_MAX = 1900;
  var WORDS_MAX = 700; // parte do link que as palavras do comprador podem ocupar

  var OPTION = 'block w-full rounded-2xl border px-5 py-4 text-left text-lg ';
  var FIELD = 'w-full rounded-2xl border border-line bg-surface-strong px-4 py-3 text-ink focus:border-gold focus:outline-none ';
  var QUIET = 'flex min-h-[3.25rem] w-full items-center justify-center rounded-full border border-gold/60 text-lg font-semibold text-gold-strong';

  var saved = Library.get('refund', {}) || {};
  var answers = saved.answers && typeof saved.answers === 'object' ? saved.answers : {};
  var index = typeof saved.index === 'number' ? saved.index : 0;
  var phase = saved.phase === 'steps' || saved.phase === 'decision' ? saved.phase : 'intro';
  var decision = null; // a opção escolhida na última tela
  var skipped = false; // chegou à última tela pelo "Skip the questions"
  var email = '';      // o e-mail da compra: só na tela e no texto do pedido
  var words = '';      // "Anything you want us to know", de quem pulou
  var error = '';

  function save() {
    unsaved.hidden = Library.set('refund', { answers: answers, index: index, phase: phase });
  }

  function add(parent, tag, className, text) {
    var el = parent.appendChild(document.createElement(tag));
    if (className) el.className = className;
    if (text != null) el.textContent = text;
    return el;
  }

  function button(parent, className, text, action) {
    var el = add(parent, 'button', className, text);
    el.type = 'button';
    el.addEventListener('click', action);
    return el;
  }

  function named(text) {
    return text.split('{NAME}').join(Library.name() || 'friend');
  }

  function find(options, value) {
    return options.filter(function (option) { return option.value === value; })[0];
  }

  // Os passos que valem agora: as seções de um Locked product só entram para
  // quem o marcou em "which_products", e um passo com showIf depende de outra resposta.
  function steps() {
    var products = [].concat(answers.which_products || []).map(function (value) {
      return String(value).replace(/_/g, '-');
    });
    var list = [];
    flow.sections.forEach(function (section) {
      if (section.product && products.indexOf(section.product) < 0) return;
      section.steps.forEach(function (step) {
        if (step.showIf && !chosen(step.showIf.step).some(function (value) {
          return step.showIf.in.indexOf(value) >= 0;
        })) return;
        list.push({ step: step, section: section.title });
      });
    });
    return list;
  }

  // As respostas de um passo, sempre como lista (vazia quando não respondeu).
  function chosen(id) {
    var answer = answers[id];
    return Array.isArray(answer) ? answer : answer ? [String(answer)] : [];
  }

  // As mesmas respostas, por extenso: o rótulo que o comprador leu em cada opção.
  function labels(step) {
    return chosen(step.id).map(function (value) {
      var option = find(step.options, value);
      return option ? option.label : value;
    });
  }

  function answer(id, value) {
    if (value.length) answers[id] = value;
    else delete answers[id];
    save();
  }

  // Troca de tela: volta ao topo e leva o foco ao título.
  function show(next) {
    phase = next;
    error = '';
    if (phase !== 'done') save();
    else unsaved.hidden = true; // o pedido já está escrito na tela
    render();
    var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    window.scrollTo({ top: 0, behavior: still ? 'auto' : 'smooth' });
    var title = root.querySelector('h1');
    title.tabIndex = -1;
    title.focus({ preventScroll: true });
  }

  // Redesenha a mesma tela depois de um toque numa opção, sem perder o foco dela.
  function redraw(value) {
    render();
    var again = root.querySelector('[data-value="' + value + '"]');
    if (again) again.focus({ preventScroll: true });
  }

  function render() {
    root.textContent = '';
    ({ intro: intro, steps: question, decision: decide, done: done })[phase]();
  }

  function back() {
    if (phase === 'decision') {
      decision = null;
      var wasSkipped = skipped;
      skipped = false;
      show(wasSkipped && !Object.keys(answers).length ? 'intro' : 'steps');
    } else if (index === 0) {
      show('intro');
    } else {
      index -= 1;
      show('steps');
    }
  }

  function next() {
    if (index + 1 >= steps().length) return show('decision');
    index += 1;
    show('steps');
  }

  function backButton(parent, className) {
    return button(parent, className + 'inline-flex min-h-[2.75rem] items-center text-lg text-gold underline', '‹ Back', back);
  }

  function skipButton() {
    button(root, 'mt-8 block w-full text-center text-base text-faint underline', flow.intro.skip, function () {
      skipped = true;
      decision = 'refund';
      show('decision');
    });
  }

  // A Library não sabe a data da compra: a garantia é explicada, sem contar os dias.
  function guarantee(parent) {
    add(parent, 'p', 'mb-5 rounded-2xl border border-line px-4 py-3 text-base text-muted',
      'Your guarantee lasts 90 days from the day of your purchase.');
  }

  function paragraphs(list) {
    var box = add(root, 'div', 'mt-5 space-y-4 text-lg leading-relaxed text-ink');
    list.forEach(function (text) { add(box, 'p', '', named(text)); });
  }

  function intro() {
    add(root, 'h1', 'font-serif text-[2rem] leading-tight focus:outline-none', named(flow.intro.title));
    paragraphs(flow.intro.paragraphs);
    guarantee(add(root, 'div', 'mt-6'));
    button(root, 'btn-gold w-full text-lg', Object.keys(answers).length ? 'Continue where I stopped' : flow.intro.start, function () {
      show('steps');
    });
    skipButton();
  }

  function question() {
    var list = steps();
    index = Math.max(0, Math.min(index | 0, list.length - 1));
    var step = list[index].step;
    var picked = chosen(step.id);

    var top = add(root, 'div', 'mb-4 flex items-center justify-between gap-4');
    backButton(top, '');
    add(top, 'span', 'text-base text-faint', (index + 1) + ' of ' + list.length);
    var bar = add(root, 'div', 'mb-5 h-1.5 overflow-hidden rounded-full bg-surface-strong');
    bar.setAttribute('aria-hidden', 'true');
    add(bar, 'div', 'h-full rounded-full bg-gold').style.width = Math.round((index + 1) / (list.length + 1) * 100) + '%';
    add(root, 'p', 'text-base font-semibold uppercase tracking-[0.14em] text-gold', list[index].section);
    add(root, 'h1', 'mt-2 font-serif text-[1.7rem] leading-tight focus:outline-none', named(step.question)).id = 'refund-question';
    if (step.help) add(root, 'p', 'mt-2 text-base text-muted', named(step.help));

    if (step.type === 'text') {
      var field = add(root, 'textarea', 'mt-5 min-h-[9rem] text-lg ' + FIELD);
      field.maxLength = 1500;
      field.placeholder = step.placeholder || '';
      field.setAttribute('aria-labelledby', 'refund-question');
      field.value = picked[0] || '';
      field.addEventListener('input', function () { answer(step.id, field.value); });
    } else {
      var options = add(root, 'div', 'mt-5 space-y-3');
      step.options.forEach(function (option) {
        var on = picked.indexOf(option.value) >= 0;
        var el = button(options, OPTION + (on ? 'border-gold bg-gold/15 text-white' : 'border-line text-ink'), '', function () {
          if (step.type !== 'multi') answer(step.id, option.value);
          else answer(step.id, step.options.map(function (other) { return other.value; }).filter(function (value) {
            return value === option.value ? !on : picked.indexOf(value) >= 0;
          }));
          redraw(option.value);
        });
        el.setAttribute('aria-pressed', String(on));
        el.setAttribute('data-value', option.value);
        if (step.type === 'multi') add(el, 'span', 'mr-2 text-gold', on ? '☑' : '☐');
        el.appendChild(document.createTextNode(option.label));
      });
      // A réplica de cada resposta escolhida, com o atalho que a acompanha.
      var replies = step.options.filter(function (option) { return option.reply && picked.indexOf(option.value) >= 0; });
      if (replies.length) {
        var box = add(root, 'div', 'mt-5 space-y-3');
        replies.forEach(function (option) {
          var card = add(box, 'div', 'card border-gold/50 px-5 py-4');
          add(card, 'p', 'text-lg leading-relaxed text-ink', named(option.reply));
          if (option.action) {
            add(card, 'a', 'mt-3 inline-flex min-h-[2.9rem] items-center justify-center rounded-full border border-gold/70 px-5 text-base font-semibold text-gold-strong', option.action.label).href = option.action.href;
          }
        });
      }
    }

    if (step.type === 'text' || picked.length) button(root, 'btn-gold mt-6 w-full text-lg', 'Continue', next);
    else button(root, 'mt-6 block w-full text-center text-base text-faint underline', 'Skip this question', next);
    skipButton();
  }

  function decide() {
    backButton(root, 'mb-4 ');
    guarantee(root);
    add(root, 'h1', 'font-serif text-[1.8rem] leading-tight focus:outline-none', named(flow.decision.question));
    if (flow.decision.help && !skipped) add(root, 'p', 'mt-2 text-base text-muted', flow.decision.help);
    var options = add(root, 'div', 'mt-5 space-y-3');
    flow.decision.options.forEach(function (option) {
      var on = decision === option.value;
      var el = button(options, OPTION + (on ? 'border-gold bg-gold/15 text-white' : 'border-line text-ink'), option.label, function () {
        decision = option.value;
        error = '';
        redraw(option.value);
      });
      el.setAttribute('aria-pressed', String(on));
      el.setAttribute('data-value', option.value);
    });
    if (!decision) return;

    var box = add(root, 'div', 'mt-5');
    add(box, 'p', 'card border-gold/50 px-5 py-4 text-lg leading-relaxed text-ink', named(find(flow.decision.options, decision).reply));
    if (SENDS[decision]) {
      // Sem conta, o suporte acha o pedido pelo e-mail usado na compra.
      var label = add(box, 'label', 'mt-5 block');
      add(label, 'span', 'mb-2 block text-base text-ink', 'The email you used when you bought');
      var field = add(label, 'input', 'text-xl ' + FIELD);
      field.type = 'email';
      field.inputMode = 'email';
      field.autocomplete = 'email';
      field.maxLength = 254;
      field.setAttribute('autocapitalize', 'none');
      field.value = email;
      field.addEventListener('input', function () { email = field.value; });
      if (skipped) {
        label = add(box, 'label', 'mt-5 block');
        add(label, 'span', 'mb-2 block text-base text-ink', 'Anything you want us to know (optional)');
        var more = add(label, 'textarea', 'min-h-[7rem] text-lg ' + FIELD);
        more.maxLength = 1500;
        more.value = words;
        more.addEventListener('input', function () { words = more.value; });
      }
    }
    if (error) add(box, 'p', 'mt-4 text-base text-red-200', error).setAttribute('role', 'alert');
    button(box, 'btn-gold mt-5 w-full text-lg', SENDS[decision] ? 'Send it' : 'Confirm', function () {
      email = email.trim().toLowerCase();
      if (SENDS[decision] && !EMAIL.test(email)) {
        error = 'Please type the email you used when you bought, so we can find your order.';
        render();
        root.querySelector('input').focus();
        return;
      }
      // Quem fica não deixa pedido pela metade; nos outros casos as respostas
      // continuam no aparelho, para voltar ou refazer o e-mail.
      if (decision === 'keep') Library.set('refund', {});
      show('done');
      // Abre o aplicativo de e-mail, ainda dentro do toque em "Send it".
      var open = root.querySelector('[data-request-mail]');
      if (open) open.click();
    });
  }

  function done() {
    var end = flow.done[decision];
    add(root, 'h1', 'font-serif text-[2rem] leading-tight focus:outline-none', named(end.title));
    paragraphs(end.paragraphs);
    if (!SENDS[decision]) {
      add(root, 'a', 'btn-gold mt-8 w-full text-lg', 'Back to my library').href = '/app/';
      return;
    }

    var request = compose();
    var open = add(root, 'a', 'btn-gold mt-8 w-full text-lg', 'Open my email app');
    open.href = request.mailto;
    open.setAttribute('data-request-mail', '');
    add(root, 'p', 'mt-3 text-center text-base text-muted', 'Your email opens with everything already written. Just tap send.');

    var card = add(root, 'div', 'card mt-8 px-5 py-4');
    add(card, 'p', 'font-serif text-xl text-ink', 'Your email did not open?');
    var where = add(card, 'p', 'mt-1 text-base text-muted', 'Write to ');
    add(where, 'a', 'break-all text-gold underline').setAttribute('data-support', '');
    where.appendChild(document.createTextNode(' from any email you use, and paste this text:'));
    var text = add(card, 'p', 'mt-4 whitespace-pre-wrap break-words rounded-2xl border border-line bg-surface-strong px-4 py-3 text-base text-ink', request.text);
    var status = document.createElement('p');
    button(card, QUIET + ' mt-4', 'Copy the text', function () { copy(request.text, text, status); });
    card.appendChild(status).className = 'mt-3 text-center text-base text-muted';
    status.setAttribute('role', 'status');
    Library.fill(card);

    add(root, 'a', 'mt-8 block text-center text-lg text-gold underline', 'Back to my library').href = '/app/';
  }

  function copy(text, box, status) {
    function tell(copied) {
      status.textContent = copied ? 'Copied.' : 'Press and hold the text to copy it.';
    }
    function bySelection() {
      var range = document.createRange();
      range.selectNodeContents(box);
      var selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      var copied = false;
      try { copied = document.execCommand('copy'); } catch (e) {}
      tell(copied);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { tell(true); }, bySelection);
    } else {
      bySelection();
    }
  }

  // Texto colado pode trazer metade de um emoji, que o encodeURIComponent recusa.
  function encode(text) {
    try {
      return encodeURIComponent(text);
    } catch (e) {
      return encodeURIComponent(text.replace(/[\uD800-\uDFFF]/g, ''));
    }
  }

  // O pedido: o texto completo, para a tela, e o link que abre o e-mail já escrito.
  function compose() {
    var list = steps();
    var answered = list.filter(function (item) { return chosen(item.step.id).length; });
    var own = [(chosen('own_words')[0] || '').trim(), words.trim()].filter(Boolean).join('\n');
    var head = [
      SENDS[decision] + ' - Time To Flourish',
      'Decision: ' + find(flow.decision.options, decision).label,
      'First name: ' + Library.name(),
      'Email used when buying: ' + email,
      'Questions answered: ' + answered.length + ' of ' + list.length + (skipped ? ' (skipped the rest)' : '')
    ];

    // Na tela: cada pergunta respondida com a resposta por extenso.
    var full = head.slice();
    if (own) full.push('', 'In my own words:', own);
    var section = '';
    answered.forEach(function (item) {
      var step = item.step;
      if (step.type === 'text') return;
      if (item.section !== section) full.push('', (section = item.section).toUpperCase());
      full.push('', step.question);
      labels(step).forEach(function (label) { full.push('- ' + label); });
    });

    // No link: o essencial primeiro (decisão, quem é, as palavras do comprador)
    // e depois as respostas, uma linha por pergunta, enquanto couberem.
    var link = 'mailto:' + Library.supportEmail +
      '?subject=' + encode(SENDS[decision] + ': ' + Library.name() + ', ' + email) + '&body=';
    var note = '\r\n\r\n[Shortened to fit. The full text is on the request page, ready to copy.]';
    var room = MAILTO_MAX - link.length - encode(note).length;
    var body = head.join('\r\n');
    var whole = true;
    if (own) {
      var cut = Array.from(own.replace(/\s+/g, ' '));
      var kept = cut.length;
      while (kept > 0 && encode(cut.slice(0, kept).join('')).length > WORDS_MAX) kept -= 20;
      whole = kept === cut.length;
      body += '\r\n\r\nIn my own words: ' + cut.slice(0, kept).join('') + (whole ? '' : '…');
    }
    // Se nem todas couberem, ficam as da primeira e da última seção: o que
    // houve e o que o comprador quer que o suporte faça.
    var ends = [flow.sections[0].title, flow.sections[flow.sections.length - 1].title];
    var short = answered.filter(function (item) { return item.step.type !== 'text'; }).sort(function (a, b) {
      return (ends.indexOf(b.section) >= 0) - (ends.indexOf(a.section) >= 0);
    }).map(function (item) {
      return item.step.id + ': ' + labels(item.step).join('; ');
    });
    if (short.length) short.unshift('', 'Answers, in short:');
    short.every(function (line) {
      if (encode(body + '\r\n' + line).length > room) return (whole = false);
      body += '\r\n' + line;
      return true;
    });
    return { text: full.join('\n'), mailto: link + encode(body + (whole ? '' : note)) };
  }

  render();
})();
