/* Estado da Library. Único lugar que toca o armazenamento do navegador:
   uma chave guardando um JSON com o estado, outra com a sessão do Supabase Auth.
   As páginas leem e gravam por window.Library. Carregado no <head>, antes de a
   página pintar: sem sessão, a página leva à entrada (ADR 0004). O estado é a
   cópia da Conta, no servidor: desce ao abrir e sobe depois de cada mudança. */
(function () {
  'use strict';

  var KEY = 'sacredtest:library:v1';
  var SESSION = 'sacredtest:session:v1';
  var WELCOME = '/app/welcome/';
  var NAME_MAX = 40;
  // O projeto Supabase compartilhado, onde ficam as Contas. A chave pública (publishable) pode estar no código.
  var SUPABASE = 'https://rlnfpgbtlrnitbulvwkh.supabase.co';
  var SUPABASE_KEY = 'sb_publishable_m1nHvu7TK4Eb3RnOGNVOoA_1PpXKeOy';
  var here = location.pathname.replace(/index\.html$/, '');

  // Journal, pedido da Seed de volta, linhas escritas nos produtos e nomes do Family Blessing:
  // o que o comprador escreve nunca vai para a reserva.
  var PRIVATE = ['journal', 'refund', 'notes', 'family'];

  // Do aparelho, nunca da Conta: de quem é a cópia, o passo a passo de instalar e a primeira visita
  // já vistos neste aparelho, e a marca de mudança que ainda não subiu para a Conta.
  var DEVICE = ['email', 'install', 'seen', 'unsynced'];

  // O armazenamento local do aparelho, ou null quando o navegador o recusa
  // (tocar nele lança erro, ou nem a primeira gravação entra).
  var store = null;
  try {
    store = window.localStorage;
    if (store.getItem(KEY) === null) {
      store.setItem(KEY + ':probe', '1');
      store.removeItem(KEY + ':probe');
    }
  } catch (e) {
    store = null;
  }

  // Sem armazenamento, o estado vive numa reserva enquanto a aba estiver aberta:
  // window.name, que o próximo site aberto na aba consegue ler, e por isso as
  // chaves PRIVATE ficam só na memória desta página. Com armazenamento, a
  // reserva nunca é lida: outro site pode ter escrito nela antes de mandar o
  // comprador para cá.
  var memory = {};

  function parse(raw) {
    try {
      var state = JSON.parse(raw);
      if (state && typeof state === 'object' && !Array.isArray(state)) return state;
    } catch (e) {}
    return {};
  }

  function read() {
    if (store) {
      try { return parse(store.getItem(KEY)); } catch (e) { return {}; }
    }
    var state = window.name.indexOf(KEY) === 0 ? parse(window.name.slice(KEY.length)) : {};
    PRIVATE.forEach(function (key) {
      delete state[key];
      if (Object.prototype.hasOwnProperty.call(memory, key)) state[key] = memory[key];
    });
    return state;
  }

  // Devolve true só quando o aparelho guardou de verdade.
  function write(state) {
    if (store) {
      try {
        store.setItem(KEY, JSON.stringify(state));
        return true;
      } catch (e) {
        return false;
      }
    }
    var open = {};
    Object.keys(state).forEach(function (key) {
      if (PRIVATE.indexOf(key) < 0) open[key] = state[key];
      else memory[key] = state[key];
    });
    window.name = KEY + JSON.stringify(open);
    return false;
  }

  // Um e-mail nunca vale como nome: quem digitou o e-mail na caixa do nome ganha a pergunta de novo.
  function cleanName(value) {
    var name = String(value == null ? '' : value).replace(/\s+/g, ' ').trim().slice(0, NAME_MAX);
    return name.indexOf('@') < 0 ? name : '';
  }

  // Qualquer e-mail entra (dono, 04/12/2026: a compra ainda não é conferida): basta texto, @, texto.
  function cleanEmail(value) {
    var email = String(value == null ? '' : value).trim().toLowerCase();
    return /^[^\s@<>"']+@[^\s@<>"']+$/.test(email) && email.length <= 120 ? email : '';
  }

  function pad(n) { return (n < 10 ? '0' : '') + n; }

  // JSON com as chaves em ordem: o servidor (jsonb) não guarda a ordem em que elas foram escritas.
  function canon(value) {
    return JSON.stringify(value, function (key, v) {
      if (!v || typeof v !== 'object' || Array.isArray(v)) return v;
      return Object.keys(v).sort().reduce(function (sorted, k) { sorted[k] = v[k]; return sorted; }, {});
    });
  }

  // A sessão do Supabase Auth: { email, user_id, access_token, refresh_token, expires_at (segundos) }. Fica no
  // armazenamento do aparelho; sem ele, só na memória desta página, nunca na reserva (window.name):
  // quem tem a sessão abre a Conta.
  var sessionMemory = null;

  function readSession() {
    var session = sessionMemory;
    if (store) {
      try { session = parse(store.getItem(SESSION)); } catch (e) { session = null; }
    }
    return session && typeof session.access_token === 'string' && typeof session.refresh_token === 'string' &&
      typeof session.expires_at === 'number' && typeof session.user_id === 'string' && cleanEmail(session.email) ? session : null;
  }

  // Devolve true só quando o aparelho guardou de verdade.
  function writeSession(session) {
    sessionMemory = session;
    if (!store) return false;
    try {
      if (session) store.setItem(SESSION, JSON.stringify(session));
      else store.removeItem(SESSION);
      return true;
    } catch (e) {
      return false;
    }
  }

  function failure(status, error) {
    var e = new Error('supabase ' + status);
    e.status = status;   // 0: sem internet
    e.error = error;     // o motivo que a função da conta deu, ex.: 'used'
    return e;
  }

  // Um pedido ao Supabase. Resolve com o JSON da resposta; rejeita com failure().
  function call(path, options) {
    return fetch(SUPABASE + path, options).then(function (res) {
      return res.json().catch(function () { return null; }).then(function (data) {
        if (res.ok) return data;
        throw failure(res.status, data && data.error);
      });
    }, function () {
      throw failure(0);
    });
  }

  // Pede uma sessão ao Auth (grant: 'password' ou 'refresh_token'). A validade conta pelo relógio do
  // aparelho, que pode estar errado: por isso expires_in, não expires_at.
  function grant(type, body) {
    return call('/auth/v1/token?grant_type=' + type, {
      method: 'POST',
      headers: { apikey: SUPABASE_KEY, 'content-type': 'application/json' },
      body: JSON.stringify(body)
    }).then(function (data) {
      return {
        email: cleanEmail(data && data.user && data.user.email),
        user_id: data && data.user && data.user.id,
        access_token: data && data.access_token,
        refresh_token: data && data.refresh_token,
        expires_at: Date.now() / 1000 + Number(data && data.expires_in)
      };
    });
  }

  // Apaga a sessão e todas as cópias da Library neste aparelho: a da conta aberta e a de cada outra
  // conta que já entrou nele (guardadas por setEmail). Fica só o passo a passo de instalar, que é do aparelho.
  function wipe() {
    var install = read().install;
    writeSession(null);
    memory = {};
    if (store) {
      try {
        var keys = [];
        for (var i = 0; i < store.length; i++) keys.push(store.key(i));
        keys.forEach(function (key) { if (key && key.indexOf(KEY) === 0) store.removeItem(key); });
      } catch (e) {}
    }
    write(install ? { install: install } : {});
  }

  // Leva à entrada. Sem query (sem sessão), volta depois para esta página. Com query (?refunded, ?not-found),
  // a Library fechou para este e-mail: antes, a sessão e todas as cópias do aparelho saem.
  function leave(query) {
    if (query) wipe();
    else if (here === WELCOME) return;
    document.documentElement.style.display = 'none';
    location.replace(WELCOME + (query || '?next=' + encodeURIComponent(location.pathname + location.search + location.hash)));
  }

  // Renova a sessão uma vez só, mesmo pedida por dois lugares ao mesmo tempo. O servidor recusou
  // (sessão encerrada, senha trocada): a sessão sai e a página leva à entrada. Sem internet, fica.
  var renewing = null;
  function renew(session) {
    if (!renewing) {
      renewing = grant('refresh_token', { refresh_token: session.refresh_token }).then(function (fresh) {
        renewing = null;
        writeSession(fresh);
        return fresh;
      }, function (e) {
        renewing = null;
        if (e.status === 400 || e.status === 401) {
          writeSession(null);
          leave();
        }
        throw e;
      });
    }
    return renewing;
  }

  // A Conta: o estado sem as chaves do aparelho.
  function conta(state) {
    var out = {};
    Object.keys(state).forEach(function (key) {
      if (DEVICE.indexOf(key) < 0) out[key] = state[key];
    });
    return out;
  }

  var edits = 0;       // mudanças feitas nesta página: a Conta que desce no meio de uma não a apaga
  var pushing = null;  // a gravação em andamento
  var again = false;   // mudou de novo durante ela: grava outra vez quando ela terminar

  // Grava a Conta inteira com a cópia do aparelho (a última gravação vence). Nunca rejeita: sem
  // internet, a marca `unsynced` fica e a cópia sobe quando a internet voltar ou a Library abrir.
  function push() {
    if (pushing) {
      again = true;
      return pushing;
    }
    var session = readSession();
    var state = read();
    if (!session || session.email !== cleanEmail(state.email)) return Promise.resolve();
    var sent = conta(state);
    pushing = Library.rest('/rest/v1/library_accounts', {
      method: 'POST',
      headers: { 'content-type': 'application/json', prefer: 'resolution=merge-duplicates,return=minimal' },
      body: JSON.stringify({ user_id: session.user_id, state: sent, updated_at: new Date().toISOString() })
    }).then(function () {
      var now = read();
      if (now.unsynced && canon(conta(now)) === canon(sent)) {
        delete now.unsynced;
        write(now);
      }
    }, function () {}).then(function () {
      pushing = null;
      if (!again) return;
      again = false;
      return push();
    });
    return pushing;
  }

  // Com mudança que ainda não subiu, ela sobe; senão a Conta desce e substitui a cópia, e a página
  // se redesenha. Conta vazia: sobe o que o aparelho tem. Resolve false quando a Conta estava vazia,
  // true nos outros casos (sem internet, fica a cópia do aparelho).
  function sync() {
    if (read().unsynced) return push().then(function () { return true; });
    var email = cleanEmail(read().email);
    var at = edits;
    return Library.rest('/rest/v1/library_accounts?select=state').then(function (rows) {
      var state = read();
      var session = readSession();
      if (!session || session.email !== email || cleanEmail(state.email) !== email) return true;  // outra conta entrou
      if (edits !== at || state.unsynced) return push().then(function () { return true; });
      var saved = rows && rows[0] && rows[0].state;
      if (!saved || typeof saved !== 'object' || Array.isArray(saved)) return push().then(function () { return false; });
      var next = conta(saved);
      ['email', 'install', 'seen'].forEach(function (key) {
        if (Object.prototype.hasOwnProperty.call(state, key)) next[key] = state[key];
      });
      // As páginas já se redesenham quando voltam a aparecer: assim a Conta que desceu aparece na hora,
      // com o nome corrigido noutro aparelho (ticket 30).
      if (canon(next) !== canon(state) && write(next) && !document.hidden) {
        Library.fill();
        document.dispatchEvent(new Event('visibilitychange'));
      }
      return true;
    }, function () { return true; });
  }

  var Library = {
    supportEmail: 'support@thesacredtest.com',

    get: function (key, fallback) {
      var state = read();
      return Object.prototype.hasOwnProperty.call(state, key) ? state[key] : fallback;
    },

    // Grava e devolve se o aparelho guardou. false: o valor some ao fechar a
    // aba (ou a página, para Journal e pedido), e a página avisa o comprador.
    // Com a sessão de quem é a cópia, a mudança sobe para a Conta em segundo plano.
    set: function (key, value) {
      var state = read();
      var session = readSession();
      var changed = DEVICE.indexOf(key) < 0 && canon(state[key]) !== canon(value) &&
        !!session && session.email === cleanEmail(state.email);
      state[key] = value;
      if (changed) {
        state.unsynced = true;
        edits++;
      }
      var kept = write(state);
      if (changed) push();
      return kept;
    },

    name: function () { return cleanName(Library.get('name', '')); },

    // Grava o primeiro nome e o reescreve na página. Devolve o nome gravado,
    // ou '' (sem gravar) quando veio vazio.
    setName: function (value) {
      var name = cleanName(value);
      if (name) {
        Library.set('name', name);
        Library.fill();
      }
      return name;
    },

    email: function () { return cleanEmail(Library.get('email', '')); },

    // Grava o e-mail e devolve o que gravou, ou '' (sem gravar) quando não é um e-mail.
    // Cada e-mail é uma conta: e-mail novo neste aparelho começa vazio (nome, Mornings,
    // Journal, produtos), e a conta que sai fica guardada em KEY:<e-mail> até o e-mail
    // dela entrar de novo. Instalar o app é do aparelho e passa de uma conta para a outra.
    setEmail: function (value) {
      var email = cleanEmail(value);
      if (!email) return '';
      var state = read();
      var current = cleanEmail(state.email);
      if (current && current !== email) {
        var next = {};
        if (store) {
          try {
            store.setItem(KEY + ':' + current, JSON.stringify(state));
            var saved = store.getItem(KEY + ':' + email);
            if (saved !== null) next = parse(saved);
            store.removeItem(KEY + ':' + email);
          } catch (e) {
            return '';   // sem guardar a conta que sai, não troca: nada dela se perde
          }
        }
        memory = {};
        if (state.install) next.install = state.install;
        state = next;
      }
      state.email = email;
      write(state);
      return email;
    },

    // A sessão do Supabase Auth neste aparelho ({ email, ... }), ou null.
    session: readSession,

    // Entra com e-mail e senha no Supabase Auth: guarda a sessão, passa o aparelho para a conta desse
    // e-mail (setEmail) e baixa a Conta; na primeira entrada, com a Conta vazia, sobe o que o aparelho
    // já tinha para esse e-mail. Resolve true quando o aparelho guardou a sessão, false quando não
    // guardou (ela vale só nesta página). Rejeita com .status: 400 e-mail ou senha errados, 0 sem internet.
    signIn: function (email, password) {
      return grant('password', { email: email, password: password }).then(function (session) {
        var kept = writeSession(session);
        Library.setEmail(session.email);
        // O nome vem da compra (library_buyers, só a própria linha), a menos que a Conta já traga um.
        // Sem internet agora, fica o do aparelho.
        return sync().then(function (fromConta) {
          if (fromConta && Library.name()) return;
          return Library.rest('/rest/v1/library_buyers?select=name').then(function (rows) {
            if (rows && rows[0]) Library.setName(rows[0].name);
          }, function () {});
        }).then(function () {
          return pushing;  // a página seguinte abre com a Conta já gravada
        }).then(function () { return kept; });
      });
    },

    // Sai: sobe antes o que ainda não subiu, encerra a sessão no servidor (só a deste aparelho) e apaga
    // todas as cópias do aparelho (wipe), para nenhum Journal ficar nele. Resolve false, sem sair, quando há
    // mudança que ainda não subiu e a internet não deixa subir agora.
    signOut: function () {
      return (read().unsynced ? push() : Promise.resolve()).then(function () {
        if (read().unsynced) return false;
        var session = readSession();
        var ended = session ? call('/auth/v1/logout?scope=local', {
          method: 'POST',
          headers: { apikey: SUPABASE_KEY, authorization: 'Bearer ' + session.access_token }
        }) : Promise.resolve();
        return ended.catch(function () {}).then(function () {
          wipe();
          return true;
        });
      });
    },

    // Token de acesso válido, renovado quando falta menos de um minuto.
    token: function () {
      var session = readSession();
      if (!session) return Promise.reject(failure(401));
      if (session.expires_at - 60 > Date.now() / 1000) return Promise.resolve(session.access_token);
      return renew(session).then(function (fresh) { return fresh.access_token; });
    },

    // Pedido às tabelas do Supabase (/rest/v1/...) com a sessão. options como no fetch.
    rest: function (path, options) {
      return Library.token().then(function (token) {
        var request = Object.assign({}, options);
        request.headers = Object.assign({ apikey: SUPABASE_KEY, authorization: 'Bearer ' + token }, request.headers);
        return call(path, request);
      });
    },

    // A função da conta (library-account), que não pede sessão: Library.account('link', { token: ... }).
    account: function (action, fields) {
      return call('/functions/v1/library-account', {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify(Object.assign({ action: action }, fields))
      });
    },

    // Data local de hoje, AAAA-MM-DD, calculada a cada chamada.
    today: function () {
      var now = new Date();
      return now.getFullYear() + '-' + pad(now.getMonth() + 1) + '-' + pad(now.getDate());
    },

    // Imagem do topo da página inicial: 'welcome' na primeira visita, senão a hora do dia.
    moment: function (first) {
      var hour = new Date().getHours();
      return first ? 'welcome' : hour >= 5 && hour < 12 ? 'morning' : hour >= 12 && hour < 18 ? 'afternoon' : 'evening';
    },

    // 'AAAA-MM-DD' -> Date desse dia, na hora local do aparelho.
    date: function (ymd) {
      var parts = String(ymd).split('-');
      return new Date(parts[0], parts[1] - 1, parts[2]);
    },

    // Desenha agora e de novo sempre que a página volta a aparecer: a aba volta
    // para a frente, o botão de voltar do navegador traz a página guardada, ou
    // a Library ficou aberta de um dia para o outro.
    onShow: function (draw) {
      draw();
      document.addEventListener('visibilitychange', function () { if (!document.hidden) draw(); });
      window.addEventListener('pageshow', function () { draw(); });
    },

    // Escreve o nome em [data-name] e o e-mail de suporte em [data-support],
    // sempre como texto (numa caixa de texto, como valor, menos na que a pessoa
    // está escrevendo). Roda sozinho ao carregar; chame de novo depois de
    // criar elementos marcados.
    fill: function (root) {
      var scope = root || document;
      var name = Library.name();
      Array.prototype.forEach.call(scope.querySelectorAll('[data-name]'), function (el) {
        if (el.tagName !== 'INPUT') el.textContent = name;
        else if (el !== document.activeElement) el.value = name;
      });
      Array.prototype.forEach.call(scope.querySelectorAll('[data-support]'), function (el) {
        el.textContent = Library.supportEmail;
        if (el.tagName === 'A') el.href = 'mailto:' + Library.supportEmail;
      });
    }
  };

  window.Library = Library;

  if (!readSession() && here !== WELCOME) {
    leave();
    return;
  }
  // A cada página aberta com sessão: pergunta a situação do Comprador da Library (Library.rest renova a
  // sessão vencida, e a recusada leva à entrada). Reembolsado (ticket 28): a sessão e as cópias do aparelho
  // saem, mesmo o que não subiu, e a entrada mostra a mensagem de reembolso. Sessão sem Comprador da Library
  // (uma conta do mesmo cadastro que nunca comprou a Library): o mesmo, com a mensagem de compra não achada.
  // E a Conta desce (ou sobe o que ficou sem subir). Sem internet, a Library continua aberta com a cópia do
  // aparelho, que sobe quando a internet voltar.
  if (readSession()) {
    Library.rest('/rest/v1/library_buyers?select=status').then(function (rows) {
      if (Array.isArray(rows) && !rows.length) leave('?not-found');
      else if (rows && rows[0] && rows[0].status === 'refunded') leave('?refunded');
    }, function () {});
    sync();
  }
  window.addEventListener('online', function () {
    if (readSession()) sync();
  });

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { Library.fill(); });
  } else {
    Library.fill();
  }
})();
