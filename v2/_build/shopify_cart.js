  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var PD = window.PD || { slugs: {}, products: {} }, FREE = 150, cart = { items: [], item_count: 0, total_price: 0 };
  function money(v) { return '$' + (Math.round(v * 100) / 100).toFixed(v % 1 ? 2 : 0); }
  function norm(t) { return String(t || '').split(' · ')[0].toLowerCase().replace(/tub|bag|\s/g, ''); }
  function api(url, body) {
    return fetch(url, body ? { method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' }, body: JSON.stringify(body) } : { headers: { 'Accept': 'application/json' } })
      .then(function (r) { return r.json().then(function (d) { if (!r.ok) throw new Error(d.description || d.message || 'Cart error'); return d; }); });
  }
  var drawer = $('[data-cart]'), scrim = $('.cart-scrim');
  function open() { if (!drawer) return; drawer.hidden = false; void drawer.offsetWidth; drawer.classList.add('open'); drawer.setAttribute('aria-hidden', 'false'); scrim.hidden = false; }
  function close() { if (!drawer) return; drawer.classList.remove('open'); setTimeout(function () { if (!drawer.classList.contains('open')) drawer.hidden = true; }, 300); drawer.setAttribute('aria-hidden', 'true'); scrim.hidden = true; }
  $$('[data-cart-open]').forEach(function (b) { b.addEventListener('click', open); });
  $$('[data-cart-close]').forEach(function (b) { b.addEventListener('click', close); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
  function change(key, qty) { api('/cart/change.js', { id: key, quantity: qty }).then(function (c) { cart = c; render(); }).catch(function (e) { toast(e.message); }); }
  function render() {
    $$('[data-cart-count]').forEach(function (c) { c.textContent = cart.item_count; c.setAttribute('data-n', cart.item_count); });
    var box = $('[data-cart-items]'); if (!box) return;
    box.innerHTML = cart.items.length ? '' : '<p class="cart-empty">Your cart is empty.<br><a href="/collections/all" style="font-weight:700">Shop the range →</a></p>';
    cart.items.forEach(function (it) {
      var row = document.createElement('div'); row.className = 'ci';
      row.innerHTML = '<img alt=""><div><b></b><p class="small muted"></p><div class="qty"><button type="button" aria-label="Fewer">−</button><span></span><button type="button" aria-label="More">+</button><button class="rm" type="button">Remove</button></div></div><b class="pr"></b>';
      if (it.image) row.querySelector('img').src = it.image;
      var bits = [];
      if (it.variant_title && it.variant_title !== 'Default Title') bits.push(it.variant_title);
      if (it.selling_plan_allocation) bits.push(it.selling_plan_allocation.selling_plan.name);
      if (it.properties && it.properties.Bundle) bits.push('Bundle');
      row.querySelector('div > b').textContent = it.product_title; row.querySelector('.small').textContent = bits.join(' · ');
      row.querySelector('.qty span').textContent = it.quantity; row.querySelector('.pr').textContent = money(it.final_line_price / 100);
      var bs = row.querySelectorAll('.qty button');
      bs[0].onclick = function () { change(it.key, Math.max(1, it.quantity - 1)); };
      bs[1].onclick = function () { change(it.key, it.quantity + 1); };
      bs[2].onclick = function () { change(it.key, 0); };
      box.appendChild(row);
    });
    var sub = cart.total_price / 100;
    $('[data-cart-sub]').textContent = money(sub);
    var co = $('[data-checkout]'); if (co) co.style.display = cart.items.length ? '' : 'none';
    var left = FREE - sub, fill = $('[data-ship-fill]'), msg = $('[data-ship-msg]');
    fill.style.width = Math.min(100, sub / FREE * 100) + '%';
    msg.innerHTML = sub === 0 ? 'Free metro delivery on orders over <b>$' + FREE + '</b>.' : (left > 0 ? 'You\'re <b>' + money(left) + '</b> away from free metro delivery.' : '<b>Free metro delivery unlocked.</b>');
  }
  var triedBundle = -1;
  function bundleCode() {
    var has = cart.items.filter(function (it) { return it.properties && it.properties.Bundle; }).length >= 2;
    var on = (cart.discount_codes || []).some(function (d) { return String(d.code).toUpperCase() === 'BUNDLE' && d.applicable; });
    if (!has || on || triedBundle === cart.item_count) return;
    triedBundle = cart.item_count;
    api('/cart/update.js', { discount: 'BUNDLE' }).then(function (c) { cart = c; render(); }).catch(function () {});
  }
  function refresh() { return api('/cart.js').then(function (c) { cart = c; render(); bundleCode(); }); }
  function productFor(id) {
    var slug = String(id).replace(/-(sub|bundle)$/, '').replace(/-1kg$/, '');
    return PD.products[PD.slugs[slug] || slug];
  }
  function variantFor(p, item) {
    var want = norm(item.size), vs = p.variants, i;
    for (i = 0; i < vs.length; i++) if (norm(vs[i].title) === want) return vs[i];
    if (/-1kg-bundle$/.test(item.id)) return vs.slice().sort(function (a, b) { return b.price - a.price; })[0];
    for (i = 0; i < vs.length; i++) if (Math.round(parseFloat(item.price) * 100) === vs[i].price) return vs[i];
    return null;
  }
  var queue = Promise.resolve();
  function add(item) {
    var p = productFor(item.id), v = p && variantFor(p, item);
    if (!v) { toast('Sorry, that size is not available right now.'); return; }
    var line = { id: v.id, quantity: 1 };
    if (/-sub$/.test(item.id) && p.plans.length) {
      var wk = (String(item.size).match(/every (\d+) weeks/) || [])[1];
      var plan = p.plans.filter(function (x) { return wk && new RegExp('(^|\\D)' + wk + '\\s*week', 'i').test(x.name); })[0] || p.plans[0];
      line.selling_plan = plan.id;
    }
    if (/bundle$/.test(item.id)) line.properties = { Bundle: 'BUNDLE' };
    queue = queue.then(function () { return api('/cart/add.js', { items: [line] }); }).then(refresh).then(open).catch(function (e) { toast(e.message); });
  }
  window.pdCartAdd = add;
  // Live prices and stock from Shopify, so the page can never disagree with checkout
  function sync() {
    $$('[data-buy]').concat($$('[data-pdp]')).forEach(function (bx) {
      var id = bx.getAttribute('data-id') || ($('[data-atc]', bx) || bx).getAttribute('data-id'), p = id && productFor(id); if (!p) return;
      var changed = false;
      $$('.sz,.size', bx).forEach(function (b) {
        var attr = b.hasAttribute('data-p') ? 'data-p' : 'data-price', v = variantFor(p, { size: b.getAttribute('data-size'), price: b.getAttribute(attr), id: id });
        if (!v) { b.disabled = true; b.hidden = true; return; }
        var old = parseFloat(b.getAttribute(attr)), now = v.price / 100;
        if (Math.abs(old - now) > 0.004) {
          b.setAttribute(attr, now);
          if (b.hasAttribute('data-pd')) b.setAttribute('data-pd', (parseFloat(b.getAttribute('data-pd')) * now / old).toFixed(2));
          changed = true;
        }
      });
      if (changed) { var on = $('.sz[aria-pressed="true"],.size[aria-pressed="true"]', bx); if (on) on.click(); }
      if (bx.hasAttribute('data-pdp') && !p.plans.length) {
        var once = $('.opt[data-mode="once"]', bx), subB = $('.opt[data-mode="sub"]', bx), how = $('[data-sub-how]', bx);
        if (once) once.click(); if (subB) subB.hidden = true; if (how) how.hidden = true;
      }
    });
    $$('[data-bundle]').forEach(function (b) { if (!PD.bundle) { var s = b.closest('section'); (s || b).hidden = true; } });
  }
  setTimeout(sync, 0);
  refresh();
