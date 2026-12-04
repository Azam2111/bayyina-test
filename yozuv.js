/* yozuv.js — Lotin / Кирилл (Bayyina bot b.yozuv)
 * Bot kirillni tanlagan o'quvchiga sahifani ?yozuv=k bilan ochadi. Shunda sahifadagi
 * barcha o'zbekcha (lotin) matn ekranda kirillga o'giriladi. Kontent (JSON) LOTINDA
 * qoladi; javob tekshirish indeks bo'yicha — o'girish natijaga ta'sir qilmaydi.
 * Arab harflari, havolalar, /buyruqlar, A0/B1 kodlari, Bayyina/Zoom kabi nomlar tegilmaydi.
 * Qoidalar bot bilan BIR XIL: bayyina_bot/services/yozuv.py, test vektorlari —
 * tests/yozuv_vektorlar.json (bu repoda: yozuv_vektorlar.json, `node yozuv_test.js`).
 * Hech narsa buzilmasligi uchun: ?yozuv=k bo'lmasa skript HECH NARSA qilmaydi.
 */
(function (root) {
  'use strict';
  var APOS = "'ʻʼ’‘`´";
  var VOW = 'aeiouAEIOU';
  var ONE = { a:'а', b:'б', d:'д', e:'е', f:'ф', g:'г', h:'ҳ', i:'и', j:'ж', k:'к', l:'л',
    m:'м', n:'н', o:'о', p:'п', q:'қ', r:'р', s:'с', t:'т', u:'у', v:'в', x:'х', y:'й',
    z:'з', c:'ц', w:'в' };
  var KEEP_WORDS = ['Bayyina','Zoom','YouTube','Google','Gmail','Payme','Click','Paynet','Uzcard',
    'Humo','Visa','Mastercard','WhatsApp','ChatGPT','iPhone','Android','Canva','Excel','Word',
    'PowerPoint','Notion','Railway','GitHub','Apple','Samsung'];
  var KEEP_ACR = ['CRM','PDF','ID','OK','SMS','VIP','CEFR','IELTS','TOEFL','FAQ','QR','URL','API',
    'USD','UZS','VPN','HTML','MP3','MP4','IT','PWA','AI','PRO'];
  var PROTECT = new RegExp(
    '<(code|pre)\\b[^>]*>[\\s\\S]*?<\\/\\1>' +
    '|<\\/?[a-z][^<>]*>' +
    '|&(?:[a-z]+|#\\d+|#x[0-9a-f]+);' +
    '|(?:https?:\\/\\/|www\\.|tg:\\/\\/)[^\\s<>"\']+' +
    '|\\bt\\.me\\/[^\\s<>"\']+' +
    '|\\b[\\w.+-]+@[\\w-]+\\.[\\w.]+\\b' +
    '|\\b[\\w-]+(?:\\.[\\w-]+)*\\.(?:uz|com|org|net|ru|me|io|app|dev|ai|html?|pdf|json|png|jpe?g|mp[34]|docx?|xlsx?)\\b(?:\\/[^\\s<>"\']*)?' +
    '|(?<![\\w\\/])@\\w+' +
    '|(?<![\\w\\/])\\/[A-Za-z_][A-Za-z0-9_]*' +
    '|\\{[^{}\\n]*\\}' +
    '|\\b[A-Za-z]{1,3}\\d[\\w.-]*' +
    '|\\b(?:' + KEEP_WORDS.join('|') + ')\\b', 'gi');
  var ACR = new RegExp('(?<![\\p{L}\\p{N}_])(?:' + KEEP_ACR.join('|') + '|[A-F])(?![\\p{L}\\p{N}_])', 'gu'); // + yakka A-F (variant harflari); chegara bot bilan bir xil

  function isLetter(ch) { return !!ch && /\p{L}/u.test(ch); }
  function isUp(ch) { return ch !== ch.toLowerCase(); }
  function cs(src, cyr) { return isUp(src) ? cyr.toUpperCase() : cyr; }

  function plain(s) {
    var out = '', n = s.length, i = 0;
    while (i < n) {
      var c = s[i], lo = c.toLowerCase(), nx = s[i + 1] || '', nx2 = s[i + 2] || '',
          prev = i > 0 ? s[i - 1] : '';
      if (!ONE.hasOwnProperty(lo)) {
        if (APOS.indexOf(c) >= 0 && c !== '' && isLetter(prev) && isLetter(nx) &&
            ONE.hasOwnProperty(prev.toLowerCase()) && ONE.hasOwnProperty(nx.toLowerCase())) {
          out += (isUp(prev) && isUp(nx)) ? 'Ъ' : 'ъ'; i++; continue;
        }
        out += c; i++; continue;
      }
      if ((lo === 'o' || lo === 'g') && nx && APOS.indexOf(nx) >= 0) {
        out += cs(c, lo === 'o' ? 'ў' : 'ғ'); i += 2; continue;
      }
      if (lo === 's' && nx && APOS.indexOf(nx) >= 0 && nx2.toLowerCase() === 'h') {
        out += cs(c, 'с') + cs(nx2, 'ҳ'); i += 3; continue;
      }
      if ((lo === 's' || lo === 'c') && nx.toLowerCase() === 'h') {
        out += cs(c, lo === 's' ? 'ш' : 'ч'); i += 2; continue;
      }
      var n1 = nx.toLowerCase();
      if (lo === 'y' && (n1 === 'o' || n1 === 'u' || n1 === 'a' || n1 === 'e')) {
        if (n1 === 'o' && nx2 && APOS.indexOf(nx2) >= 0) { out += cs(c, 'й'); i++; continue; }
        out += cs(c, { o:'ё', u:'ю', a:'я', e:'е' }[n1]); i += 2; continue;
      }
      if (lo === 'e') {
        var atStart = !isLetter(prev) && !(prev && APOS.indexOf(prev) >= 0);
        out += cs(c, (atStart || (prev && VOW.indexOf(prev) >= 0)) ? 'э' : 'е'); i++; continue;
      }
      out += cs(c, ONE[lo]); i++;
    }
    return out;
  }

  function unprotected(s) {
    var out = '', last = 0, m;
    ACR.lastIndex = 0;
    while ((m = ACR.exec(s))) { out += plain(s.slice(last, m.index)) + m[0]; last = m.index + m[0].length; }
    return out + plain(s.slice(last));
  }

  function lat2cyr(t) {
    if (!t || typeof t !== 'string' || !/[A-Za-z]/.test(t)) return t;
    var out = '', last = 0, m;
    PROTECT.lastIndex = 0;
    while ((m = PROTECT.exec(t))) {
      if (m[0] === '') { PROTECT.lastIndex++; continue; }
      if (m.index > last) out += unprotected(t.slice(last, m.index));
      out += m[0]; last = m.index + m[0].length;
    }
    if (last < t.length) out += unprotected(t.slice(last));
    return out;
  }

  var api = { lat2cyr: lat2cyr };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; return; }
  root.BayyinaYozuv = api;

  // ---------- Brauzer: rejimni aniqlash ----------
  var mode = null;
  try {
    var p = new URLSearchParams(location.search).get('yozuv');
    if (p === 'k' || p === 'l') { sessionStorage.setItem('bayyina_yozuv', p); mode = p; }
    else mode = sessionStorage.getItem('bayyina_yozuv');
  } catch (e) { mode = null; }
  api.active = (mode === 'k');
  if (!api.active) return;

  var SKIP = { SCRIPT:1, STYLE:1, TEXTAREA:1, CODE:1, PRE:1, NOSCRIPT:1, svg:1 };
  function skipEl(el) {
    for (var e = el; e && e.nodeType === 1; e = e.parentNode) {
      if (SKIP[e.nodeName] || (e.getAttribute && e.getAttribute('data-yozuv') === 'no') || e.isContentEditable) return true;
    }
    return false;
  }
  function convText(node) {
    var v = node.nodeValue;
    if (!v || !/[A-Za-z]/.test(v) || skipEl(node.parentNode)) return;
    var nv = lat2cyr(v);
    if (nv !== v) node.nodeValue = nv;
  }
  var ATTRS = ['placeholder', 'title', 'aria-label', 'alt'];
  function convAttrs(el) {
    if (skipEl(el)) return;
    for (var i = 0; i < ATTRS.length; i++) {
      var a = el.getAttribute(ATTRS[i]);
      if (a && /[A-Za-z]/.test(a)) { var na = lat2cyr(a); if (na !== a) el.setAttribute(ATTRS[i], na); }
    }
    if (el.nodeName === 'INPUT' && /^(button|submit|reset)$/i.test(el.type || '') && el.value) {
      var nv = lat2cyr(el.value); if (nv !== el.value) el.value = nv;
    }
  }
  function walk(rootNode) {
    if (!rootNode) return;
    if (rootNode.nodeType === 3) { convText(rootNode); return; }
    if (rootNode.nodeType !== 1 && rootNode.nodeType !== 9 && rootNode.nodeType !== 11) return;
    if (rootNode.nodeType === 1) { if (skipEl(rootNode)) return; convAttrs(rootNode); }
    var tw = document.createTreeWalker(rootNode, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT, null);
    var n;
    while ((n = tw.nextNode())) { if (n.nodeType === 3) convText(n); else convAttrs(n); }
  }
  function run() {
    try { if (document.title) document.title = lat2cyr(document.title); } catch (e) {}
    walk(document.body);
    try {
      new MutationObserver(function (muts) {
        for (var i = 0; i < muts.length; i++) {
          var mu = muts[i];
          if (mu.type === 'characterData') convText(mu.target);
          else if (mu.type === 'attributes') { if (mu.target.nodeType === 1) convAttrs(mu.target); }
          else for (var j = 0; j < mu.addedNodes.length; j++) walk(mu.addedNodes[j]);
        }
      }).observe(document.body, { childList: true, subtree: true, characterData: true,
        attributes: true, attributeFilter: ATTRS.concat(['value']) });
    } catch (e) {}
  }
  // Dialog oynalari (alert/confirm va Telegram popup) ham
  try {
    ['alert', 'confirm', 'prompt'].forEach(function (k) {
      var f = root[k]; if (typeof f !== 'function') return;
      root[k] = function (msg) { var a = [].slice.call(arguments); a[0] = lat2cyr(String(msg == null ? '' : msg)); return f.apply(root, a); };
    });
  } catch (e) {}
  function patchTg() {
    try {
      var W = root.Telegram && root.Telegram.WebApp; if (!W || W.__yozuv) return; W.__yozuv = 1;
      ['showAlert', 'showConfirm'].forEach(function (k) {
        var f = W[k]; if (typeof f !== 'function') return;
        W[k] = function (msg) { var a = [].slice.call(arguments); a[0] = lat2cyr(String(msg)); return f.apply(W, a); };
      });
      if (typeof W.showPopup === 'function') {
        var sp = W.showPopup;
        W.showPopup = function (pr) {
          var a = [].slice.call(arguments);
          if (pr && typeof pr === 'object') {
            pr = Object.assign({}, pr);
            if (pr.title) pr.title = lat2cyr(pr.title);
            if (pr.message) pr.message = lat2cyr(pr.message);
            if (pr.buttons) pr.buttons = pr.buttons.map(function (b) { return b && b.text ? Object.assign({}, b, { text: lat2cyr(b.text) }) : b; });
            a[0] = pr;
          }
          return sp.apply(W, a);
        };
      }
      ['MainButton', 'SecondaryButton'].forEach(function (k) {
        var B = W[k]; if (!B) return;
        if (typeof B.setText === 'function') { var st = B.setText; B.setText = function (t) { return st.call(B, lat2cyr(t)); }; }
        if (typeof B.setParams === 'function') { var sp2 = B.setParams; B.setParams = function (o) { if (o && o.text) o = Object.assign({}, o, { text: lat2cyr(o.text) }); return sp2.call(B, o); }; }
      });
    } catch (e) {}
  }
  patchTg();
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { patchTg(); run(); });
  else run();
})(typeof window !== 'undefined' ? window : this);
