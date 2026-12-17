(function () {
  'use strict';
  var D = window.NK, $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var calmo = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var toque = matchMedia('(hover: none), (pointer: coarse)').matches;

  /* ---------- hero ---------- */
  (function () {
    var hero = $('#inicio'), canvas = $('#heroCanvas'), poster = $('#heroPoster');
    /* em pé há duas páginas: a alta e, com a barra do navegador comendo a altura, a curta */
    function curto() { return innerWidth / innerHeight < 1.05 && innerHeight <= 760; }
    var formato = innerWidth / innerHeight >= 1.05 ? 'deitado' : curto() ? 'curto' : 'pe';
    hero.classList.toggle('curto', curto());
    /* o logo só entra depois de decodificado e com a animação já rodando, para nada disputar o primeiro quadro */
    var entrou = false;
    function entra() {
      if (entrou) return;
      entrou = true;
      var i = $('#heroLogo'), vai = function () { requestAnimationFrame(function () { hero.classList.add('entrou'); }); };
      (i.decode ? i.decode() : Promise.resolve()).then(vai, vai);
    }
    setTimeout(entra, 1500);
    poster.style.backgroundImage = 'url(assets/img/hero-' + formato + '.jpg?v=1)';
    if (calmo) { canvas.remove(); entra(); return; }
    if (toque) {
      var v = document.createElement('video');
      v.muted = true; v.loop = true; v.playsInline = true; v.autoplay = true; v.setAttribute('playsinline', ''); v.setAttribute('aria-hidden', 'true');
      v.poster = 'assets/img/hero-' + formato + '.jpg?v=1';
      v.src = 'assets/video/hero-' + formato + '.mp4?v=1';
      poster.style.backgroundSize = 'contain';
      /* o iOS em Modo de Pouca Energia recusa autoplay: sem botão de play, a mesma animação segue em WebGL */
      var reserva = function () {
        if (!canvas.parentNode) return;
        v.remove();
        canvas.style.visibility = 'hidden';
        webgl(1500);
      };
      v.addEventListener('playing', function () { canvas.remove(); entra(); });
      poster.after(v);
      var tocar = v.play();
      if (tocar) tocar.catch(function (e) { if (e && e.name !== 'AbortError') reserva(); });
      setTimeout(function () { if (v.paused) reserva(); }, 1500);
    } else {
      webgl(0);
    }
    function webgl(inicio) {
    var T;
    try { T = window.heroGL(canvas, []); } catch (e) { T = null; }
    if (!T) { canvas.remove(); return; }
    var L = 'ecd', prontas = 0, tempo = inicio, vis = true, ultimo = 0, pedido = 0, escala = 1, soma = 0, conta = 0;
    function mede() {
      if (!toque) hero.classList.toggle('curto', curto());
      var d = Math.min(devicePixelRatio || 1, 2) * escala, w = Math.round(canvas.clientWidth * d), h = Math.round(canvas.clientHeight * d);
      /* limite de GPU: 4 MP bastam para o painel continuar nítido */
      var k = Math.min(1, Math.sqrt(4e6 / (w * h)));
      canvas.width = Math.round(w * k); canvas.height = Math.round(h * k);
    }
    function quadro(t) {
      pedido = requestAnimationFrame(quadro);
      if (!vis || document.hidden) { ultimo = 0; return; }
      /* tempo real: anda na frequência da tela, sem trava de quadros */
      var dt = ultimo ? Math.min(t - ultimo, 50) : 0;
      ultimo = t; tempo += dt;
      /* se a placa não der conta, baixa a resolução e mantém a fluidez */
      if (dt) { soma += dt; conta++; }
      if (conta === 45) {
        if (soma / conta > 24 && escala > .5) { escala = Math.max(.5, escala - .15); mede(); }
        soma = conta = 0;
      }
      var x = Math.min(1, tempo / 1500), intro = x;
      T.desenhar((Math.max(0, tempo - 1500) / 1000 * 12) % 180, x < 1 ? intro : undefined);
      canvas.style.visibility = '';
    }
    function sobe(p, a, depois) {
      var i = new Image(); i.decoding = 'async';
      i.onload = function () { T.carrega(p, a, i); depois && depois(); };
      i.src = 'assets/img/hero/' + L[p] + a + '.webp';
    }
    mede();
    addEventListener('resize', mede);
    new IntersectionObserver(function (e) { vis = e[0].isIntersecting; }).observe(hero);
    [0, 1, 2].forEach(function (p) {
      sobe(p, 0, function () {
        prontas++;
        if (prontas === 3) {
          pedido = requestAnimationFrame(quadro);
          setTimeout(entra, 420);
          for (var q = 0; q < 3; q++) { sobe(q, 1); sobe(q, 2); }
        }
      });
    });
    }
  })();

  /* ---------- topo e menu ---------- */
  var topo = $('#topo'), gav = $('#gaveta');
  function rolou() { topo.classList.toggle('cheio', scrollY > innerHeight * .7); }
  addEventListener('scroll', rolou, { passive: true }); rolou();
  function menu(a) { gav.hidden = !a; document.body.style.overflow = a ? 'hidden' : ''; $('#abrirMenu').setAttribute('aria-expanded', a); }
  $('#abrirMenu').onclick = function () { menu(true); };
  $('#fecharMenu').onclick = function () { menu(false); };
  $$('#gaveta a').forEach(function (a) { a.addEventListener('click', function () { menu(false); }); });

  /* ---------- entradas ---------- */
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('visto'); io.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -8% 0px' });
  $$('[data-rv]').forEach(function (e) { io.observe(e); });

  /* ---------- imagens abaixo do topo: descem todas logo depois da entrada, sem esperar a rolagem ---------- */
  var soltou = false;
  function solta() {
    if (soltou) return; soltou = true;
    $$('[data-src]').forEach(function (i) { if (i.tagName !== 'VIDEO') { i.src = i.dataset.src; i.removeAttribute('data-src'); } });
  }
  setTimeout(solta, 1700);
  ['scroll', 'pointerdown', 'keydown'].forEach(function (n) { addEventListener(n, solta, { once: true, passive: true }); });

  /* ---------- flash e trabalhos ---------- */
  var fls = $$('.fl'), cards = $$('.card'), fu = 'todos', tudo = false;
  function aplicaF() {
    var n = 0, lim = innerWidth <= 600 ? 12 : 24;
    fls.forEach(function (c) {
      var ok = fu === 'todos' || c.dataset.u === fu, m = ok && (tudo || fu !== 'todos' || n < lim);
      c.hidden = !m; if (m) n++;
    });
    $('#maisFlash').parentNode.hidden = tudo || fu !== 'todos';
  }
  function marca(caixa, b) { $$('button', caixa).forEach(function (o) { o.setAttribute('aria-pressed', o === b); }); }
  $$('#fFlash button').forEach(function (b) { b.onclick = function () { fu = b.dataset.u; marca($('#fFlash'), b); aplicaF(); }; });
  $('#maisFlash').onclick = function () { tudo = true; aplicaF(); };
  addEventListener('resize', aplicaF); aplicaF();
  $$('#fTrab button').forEach(function (b) {
    b.onclick = function () { marca($('#fTrab'), b); cards.forEach(function (c) { c.hidden = b.dataset.f !== 'todos' && c.dataset.cat !== b.dataset.f; }); };
  });

  /* ---------- pedido ---------- */
  function tema(v) { $$('[name=tema]').forEach(function (r) { r.checked = r.value === v; }); }
  function leva(texto, t) {
    $('#fIdeia').value = texto; tema(t);
    $('#form').scrollIntoView({ behavior: calmo ? 'auto' : 'smooth', block: 'start' });
    if (!toque) setTimeout(function () { $('#fNome').focus({ preventScroll: true }); }, calmo ? 0 : 700);
  }
  $$('.lt').forEach(function (b) { b.onclick = function () { leva('Quero um lettering no estilo do "' + b.dataset.l + '". A palavra é: ', 'Lettering'); }; });

  /* ---------- ampliação ---------- */
  var lb = $('#lb'), fila = [], ind = 0, voltar = null;
  function pinta() {
    var m = D.t[fila[ind].dataset.id];
    lb.classList.toggle('flash', m.k === 'flash');
    $('#lbI').src = m.s; $('#lbI').alt = m.t; $('#lbT').textContent = m.t; $('#lbN').textContent = m.n; $('#lbQ').textContent = m.q;
    $('#lbO').textContent = m.k === 'flash' ? 'Quero este' : 'Quero uma assim';
  }
  function abre(el, lista) {
    fila = lista.filter(function (c) { return !c.hidden; }); ind = fila.indexOf(el); voltar = el;
    pinta(); lb.hidden = false; document.body.style.overflow = 'hidden'; $('#lbX').focus();
  }
  function fecha(foco) { lb.hidden = true; document.body.style.overflow = ''; if (foco !== false && voltar) voltar.focus({ preventScroll: true }); }
  function anda(d) { ind = (ind + d + fila.length) % fila.length; pinta(); }
  fls.forEach(function (c) { c.onclick = function () { abre(c, fls); }; });
  cards.forEach(function (c) { c.onclick = function () { abre(c, cards); }; });
  $('#lbX').onclick = fecha; $('#lbA').onclick = function () { anda(-1); }; $('#lbB').onclick = function () { anda(1); };
  lb.addEventListener('click', function (e) { if (e.target === lb || e.target.id === 'lbM' || e.target.className === 'lb-q') fecha(); });
  var tx = null;
  lb.addEventListener('touchstart', function (e) { tx = e.touches[0].clientX; }, { passive: true });
  lb.addEventListener('touchend', function (e) { if (tx === null) return; var d = e.changedTouches[0].clientX - tx; tx = null; if (Math.abs(d) > 50) anda(d < 0 ? 1 : -1); });
  addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { if (!lb.hidden) fecha(); if (!gav.hidden) menu(false); }
    if (lb.hidden) return;
    if (e.key === 'ArrowRight') anda(1);
    if (e.key === 'ArrowLeft') anda(-1);
    if (e.key === 'Tab') { var b = $$('button', lb), i = b.indexOf(document.activeElement); e.preventDefault(); b[(i + (e.shiftKey ? -1 : 1) + b.length) % b.length].focus(); }
  });
  $('#lbO').onclick = function () {
    var m = D.t[fila[ind].dataset.id]; fecha(false);
    if (m.k === 'flash') leva('Quero o flash ' + m.c + ', ' + m.t + '.', 'Flash disponível');
    else leva('Vi o trabalho "' + m.t + '" no site e quero algo nessa linha: ', m.k === 'letra' ? 'Lettering' : 'Anime');
  };

  /* ---------- comparador ---------- */
  var comp = $('#comp'), cR = $('#compR'), arr = false;
  function poe(v) { v = Math.max(0, Math.min(100, v)); comp.style.setProperty('--p', v + '%'); cR.value = v; }
  cR.addEventListener('input', function () { poe(+cR.value); });
  function move(e) { var r = comp.getBoundingClientRect(); poe((e.clientX - r.left) / r.width * 100); }
  comp.addEventListener('pointerdown', function (e) { arr = true; if (e.pointerType === 'mouse') move(e); try { comp.setPointerCapture(e.pointerId); } catch (x) {} });
  comp.addEventListener('pointermove', function (e) { if (arr) move(e); });
  ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(function (n) { comp.addEventListener(n, function () { arr = false; }); });
  $$('.escolhe button').forEach(function (b) {
    b.onclick = function () {
      marca($('.escolhe'), b);
      $('#compB').src = 'assets/img/deca/' + b.dataset.n + '-pronta.webp';
      $('#compA').src = 'assets/img/deca/' + b.dataset.n + '-decalque.webp'; poe(50);
    };
  });

  /* ---------- vídeos tocam só quando aparecem ---------- */
  var rv = new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      var v = e.target;
      if (e.isIntersecting) { if (!v.src) v.src = v.dataset.src; if (!calmo) { var p = v.play(); if (p) p.catch(function () {}); } } else v.pause();
    });
  }, { threshold: .2 });
  $$('.reel video').forEach(function (v) { rv.observe(v); });

  /* ---------- envio ---------- */
  var envia = $('#fEnvia'), nota = $('#fNota');
  if (D.whats) { envia.textContent = 'Enviar no WhatsApp'; nota.textContent = 'O WhatsApp abre com a mensagem pronta.'; }
  $('#form').addEventListener('submit', function (e) {
    e.preventDefault();
    var nome = $('#fNome').value.trim(), er = $('#fErro');
    if (!nome) { er.textContent = 'Escreva seu nome.'; er.hidden = false; $('#fNome').focus(); return; }
    er.hidden = true;
    var t = $('[name=tema]:checked'), l = ['Olá, Nevekink! Sou *' + nome + '* e quero um orçamento.', ''];
    [['Tema', t && t.value], ['Local', $('#fLocal').value], ['Tamanho', $('#fTam').value], ['Disponibilidade', $('#fDisp').value], ['Primeira tatuagem', $('#fPrim').value], ['Ideia', $('#fIdeia').value.trim()]].forEach(function (x) { if (x[1]) l.push('*' + x[0] + ':* ' + x[1]); });
    l.push('', '(pedido enviado pelo site)');
    var m = l.join('\n');
    if (D.whats) { window.open('https://wa.me/' + D.whats + '?text=' + encodeURIComponent(m), '_blank', 'noopener'); return; }
    m = m.replace(/\*/g, ''); /* o Direct não usa negrito */
    function copiou(ok) { nota.textContent = ok ? 'Mensagem copiada. No Direct, é só colar e enviar.' : 'Não deu para copiar sozinho. Abra o Direct e conte a sua ideia por lá.'; }
    if (navigator.clipboard) navigator.clipboard.writeText(m).then(function () { copiou(true); }, function () { copiou(false); }); else copiou(false);
    window.open('https://www.instagram.com/m/' + D.ig + '/', '_blank', 'noopener');
  });
})();
