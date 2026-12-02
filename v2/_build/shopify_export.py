"""Turns the built v3 preview into a Shopify theme (static-HTML sections + real cart).
Run after make_v3.sh:  python3 v2/_build/shopify_export.py /path/to/performadog-theme
The preview stays the source of truth for layout and copy; Shopify supplies products, prices, cart and checkout."""
import os, re, sys, json, shutil

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
V3 = os.path.join(ROOT, 'v3')
OUT = sys.argv[1]
for d in ('assets', 'sections', 'snippets', 'templates', 'templates/customers', 'layout'):
    os.makedirs(os.path.join(OUT, d), exist_ok=True)

PRODUCTS = {'turkey-grain-free': 'performadog-turkey-grain-free', 'ocean-fish': 'performadog-ocean-fish', 'puppy-lamb-and-fish': 'performadog-puppy-lamb-and-fish',
            'purple-boost': 'purple-boost', 'ipurr-kangaroo': 'ipurr-kangaroo-cat-food', 'ipurr-ocean-fish': 'ipurr-grain-free-ocean-fish'}
PAGES = {'story': 'our-story', 'science': 'the-science', 'case-study': 'case-study', 'ingredients': 'ingredients', 'feeding-guide': 'feeding-guide',
         'reviews': 'reviews', 'where-to-buy': 'where-to-buy', 'delivery': 'delivery', 'faq': 'faq', 'contact': 'contact'}
PAGE_TITLES = {'case-study': 'Lab case study', 'where-to-buy': 'Where to buy', 'delivery': 'Delivery & freight'}


def url_for(name, frag=''):
    if name == 'index':
        u = '/'
    elif name == 'shop':
        u = '/collections/all'
    elif name in PRODUCTS:
        u = '/products/' + PRODUCTS[name]
    elif name in PAGES:
        u = '/pages/' + PAGES[name]
    elif name == 'library':
        u = '/blogs/journal'
    elif name.startswith('library-'):
        u = '/blogs/journal/' + name[8:]
    elif name.startswith('ingredient-'):
        u = '/blogs/ingredient-guide/' + name[11:]
    elif name.startswith('nutrient-'):
        u = '/blogs/ingredient-guide/' + name[9:]
    else:
        raise KeyError(name)
    return u + frag


assets_used = {}


def asset_name(path):
    # assets/img/real/hero.jpg -> pd-real-hero.jpg (theme assets are one flat folder)
    parts = path.split('/')
    flat = 'pd-' + '-'.join(parts[2:]) if parts[:2] == ['assets', 'img'] else 'pd-' + parts[-1]
    assets_used[path] = flat
    return flat


def rewrite(html):
    def link(m):
        attr, name, frag = m.group(1), m.group(2), m.group(3) or ''
        try:
            return f'{attr}="{url_for(name, frag)}"'
        except KeyError:
            return m.group(0)
    html = re.sub(r'(href)="([a-z0-9-]+)\.html((?:\?[a-z0-9=&;-]*)?(?:#[a-z0-9-]*)?)?"', link, html)
    html = re.sub(r'(data-[a-z-]*url)="([a-z0-9-]+)\.html(#[a-z0-9-]*)?"', link, html)
    html = re.sub(r'(src|data-ing-img|data-img|poster)="(assets/img/[^"?]+)"', lambda m: f'{m.group(1)}="{{{{ \'{asset_name(m.group(2))}\' | asset_url }}}}"', html)
    return html


def split(page):
    s = open(os.path.join(V3, page + '.html')).read()
    b = s[s.index('<body'):]
    b = b[b.index('>') + 1:]
    m0, m1 = b.index('<main'), b.rindex('</main>')
    main = b[b.index('>', m0) + 1:m1]
    return b[:m0], main, b[m1 + 7:b.rindex('<script')]


def write(rel, text):
    p = os.path.join(OUT, rel)
    open(p, 'w').write(text)


SCHEMA = lambda name: '\n{% schema %}\n' + json.dumps({'name': name, 'settings': []}) + '\n{% endschema %}\n'
TEMPLATE = lambda t: json.dumps({'sections': {'main': {'type': t, 'settings': {}}}, 'order': ['main']}, indent=2) + '\n'

# ---------- header / footer (from the home page) ----------
head, home_main, tail = split('index')
head = rewrite(head)
head = head.replace('<span class="cart-count" data-cart-count data-n="0">0</span>', '<span class="cart-count" data-cart-count data-n="{{ cart.item_count }}">{{ cart.item_count }}</span>')
head = re.sub(r' aria-current="page"', '', head)
write('sections/pd-header.liquid', head + SCHEMA('Header'))
tail = rewrite(tail)
tail = tail.replace('<p class="mono" style="opacity:.7">Preview build by Rankify</p>', '')
tail = tail.replace('<button class="btn btn-ember btn-block" type="button" data-checkout>Checkout</button><p class="small muted center" data-checkout-msg></p>',
                    '<a class="btn btn-ember btn-block" href="/checkout" data-checkout>Checkout</a>')
tail = tail.replace('Subscribe at checkout and save on every bag. Regional freight shown before you pay.', 'Metro delivery is free over $150. Regional freight is shown before you pay.')
tail = tail.replace('© 2026 Forell', '© {{ "now" | date: "%Y" }} Forell')
write('sections/pd-footer.liquid', tail + SCHEMA('Footer and cart'))

# ---------- home, collection ----------
write('sections/pd-home.liquid', rewrite(home_main) + SCHEMA('Home'))
write('templates/index.json', TEMPLATE('pd-home'))
write('sections/pd-collection.liquid', rewrite(split('shop')[1]) + SCHEMA('Collection'))
write('templates/collection.json', TEMPLATE('pd-collection'))
write('templates/list-collections.json', TEMPLATE('pd-collection'))

# ---------- products ----------
case = '{%- case product.handle -%}\n'
for slug, handle in PRODUCTS.items():
    write(f'snippets/pd-product-{slug}.liquid', rewrite(split(slug)[1]))
    case += f"{{%- when '{handle}' -%}}{{% render 'pd-product-{slug}' %}}\n"
case += '''{%- else -%}
<section class="sec"><div class="wrap pad"><div class="split"><div>{% if product.featured_image %}<img src="{{ product.featured_image | image_url: width: 900 }}" alt="{{ product.title | escape }}" style="border-radius:20px">{% endif %}</div>
<div class="stack"><h1 class="d d-lg">{{ product.title }}</h1><p class="h2">{{ product.price | money }}</p><div class="prose">{{ product.description }}</div>
{% form 'product', product %}<input type="hidden" name="id" value="{{ product.selected_or_first_available_variant.id }}"><button class="btn btn-ember" type="submit">Add to cart</button>{% endform %}</div></div></div></section>
{%- endcase -%}'''
write('sections/pd-product.liquid', case + SCHEMA('Product'))
write('templates/product.json', TEMPLATE('pd-product'))

# ---------- pages ----------
case = '{%- case page.handle -%}\n'
for slug, handle in PAGES.items():
    body = rewrite(split(slug)[1])
    if slug == 'contact':
        i, j = body.index('<form'), body.index('</form>')
        body = body[:i] + '''{% form 'contact', class: 'stack card', style: 'padding:28px' %}
{% if form.posted_successfully? %}<p class="notice"><b>Thanks, your message is on its way.</b> We reply within one business day.</p>{% endif %}
{% if form.errors %}<p class="notice">Please check your email address and try again.</p>{% endif %}
<label class="lbl" for="n">Name</label><input class="input" id="n" name="contact[name]" autocomplete="name" required>
<label class="lbl" for="e">Email</label><input class="input" id="e" name="contact[email]" type="email" autocomplete="email" required>
<label class="lbl" for="d">Your dog (breed, age, what they do)</label><input class="input" id="d" name="contact[dog]">
<label class="lbl" for="m">Message</label><textarea class="input" id="m" name="contact[body]" required></textarea>
<button class="btn btn-ember" type="submit">Send</button>{% endform %}''' + body[j + 7:]
    write(f'snippets/pd-page-{slug}.liquid', body)
    case += f"{{%- when '{handle}' -%}}{{% render 'pd-page-{slug}' %}}\n"
case += '''{%- else -%}
<section class="sec"><div class="wrap pad"><div class="stack-l" style="max-width:760px"><h1 class="d d-lg">{{ page.title }}</h1><div class="prose">{{ page.content }}</div></div></div></section>
{%- endcase -%}'''
write('sections/pd-page.liquid', case + SCHEMA('Page'))
write('templates/page.json', TEMPLATE('pd-page'))
write('templates/page.contact.json', TEMPLATE('pd-page'))

# ---------- simple templates in the same look ----------
SIMPLE = {
 'pd-blog': ('blog', '''<section class="sec"><div class="wrap pad stack-l"><div class="stack"><p class="mono steel">{{ blog.title }}</p><h1 class="d d-lg">{% if blog.handle == 'ingredient-guide' %}Every ingredient, explained{% else %}Stories, advice and answers{% endif %}</h1></div>
{% paginate blog.articles by 48 %}<div class="lgrid">{% for article in blog.articles %}<a class="lcard" href="{{ article.url }}">{% if article.image %}<div class="lph"><img src="{{ article.image | image_url: width: 600 }}" alt="{{ article.title | escape }}" loading="lazy"></div>{% endif %}<div class="lbody"><h3 class="h3">{{ article.title }}</h3><p class="small muted">{{ article.excerpt_or_content | strip_html | truncate: 120 }}</p></div></a>{% endfor %}</div>
{% if paginate.pages > 1 %}<p class="row" style="gap:16px">{% if paginate.previous %}<a class="link" href="{{ paginate.previous.url }}">Newer</a>{% endif %}{% if paginate.next %}<a class="link" href="{{ paginate.next.url }}">Older</a>{% endif %}</p>{% endif %}{% endpaginate %}</div></section>'''),
 'pd-article': ('article', '''<section class="sec"><div class="wrap pad"><article class="stack-l" style="max-width:760px;margin:0 auto"><div class="stack"><p class="mono steel"><a href="{{ blog.url }}" style="text-decoration:none">{{ blog.title }}</a></p><h1 class="d d-lg">{{ article.title }}</h1></div>
{% if article.image %}<img src="{{ article.image | image_url: width: 1200 }}" alt="{{ article.title | escape }}" style="border-radius:20px">{% endif %}<div class="prose">{{ article.content }}</div>
<div class="card" style="padding:28px"><h2 class="h3">Feed your dog like a working dog</h2><p class="muted" style="margin:8px 0 14px">Australian made, formulated with an animal nutritionist.</p><a class="btn btn-ember" href="/collections/all" style="align-self:flex-start">Shop the range</a></div></article></div></section>'''),
 'pd-search': ('search', '''<section class="sec"><div class="wrap pad stack-l"><h1 class="d d-lg">Search</h1><form action="{{ routes.search_url }}" method="get" class="row" style="gap:10px"><input class="input" type="search" name="q" value="{{ search.terms | escape }}" placeholder="Search products and articles" aria-label="Search" style="max-width:420px"><button class="btn btn-ember" type="submit">Search</button></form>
{% if search.performed %}{% if search.results_count == 0 %}<p class="muted">Nothing matched "{{ search.terms | escape }}". Try a food name or an ingredient.</p>{% else %}<div class="lgrid">{% for item in search.results %}<a class="lcard" href="{{ item.url }}">{% if item.featured_image %}<div class="lph"><img src="{{ item.featured_image | image_url: width: 600 }}" alt="" loading="lazy"></div>{% endif %}<div class="lbody"><h3 class="h3">{{ item.title }}</h3>{% if item.object_type == 'product' %}<p class="small muted">From {{ item.price | money }}</p>{% endif %}</div></a>{% endfor %}</div>{% endif %}{% endif %}</div></section>'''),
 'pd-404': ('404', '''<section class="sec"><div class="wrap pad stack-l" style="text-align:center;align-items:center"><p class="mono steel">404</p><h1 class="d d-lg">That page has gone walkabout</h1><p class="muted">The link may be old. The food is still here.</p><div class="row" style="gap:12px;justify-content:center"><a class="btn btn-ember" href="/collections/all">Shop the range</a><a class="btn btn-line" href="/">Back to home</a></div></div></section>'''),
 'pd-cart': ('cart', '''<section class="sec"><div class="wrap pad stack-l" style="max-width:820px"><h1 class="d d-lg">Your cart</h1>
{% if cart.item_count == 0 %}<p class="muted">Your cart is empty.</p><a class="btn btn-ember" href="/collections/all" style="align-self:flex-start">Shop the range</a>{% else %}
<form action="{{ routes.cart_url }}" method="post" class="stack-l">{% for item in cart.items %}<div class="ci"><img alt="" src="{{ item.image | image_url: width: 160 }}"><div><b>{{ item.product.title }}</b><p class="small muted">{{ item.variant.title }}{% if item.selling_plan_allocation %} · {{ item.selling_plan_allocation.selling_plan.name }}{% endif %}</p>
<div class="qty"><label class="sr" for="q{{ forloop.index }}">Quantity</label><input class="input" id="q{{ forloop.index }}" type="number" name="updates[]" value="{{ item.quantity }}" min="0" style="width:80px;min-height:40px"><a class="rm" href="{{ item.url_to_remove }}">Remove</a></div></div><b class="pr">{{ item.final_line_price | money }}</b></div>{% endfor %}
<div class="row between" style="align-items:baseline"><span class="mono">Subtotal</span><span class="d d-sm">{{ cart.total_price | money }}</span></div><p class="small muted">Metro delivery is free on orders over $150. Regional freight is shown before you pay.</p>
<div class="row" style="gap:12px"><button class="btn btn-line" type="submit" name="update">Update cart</button><button class="btn btn-ember" type="submit" name="checkout">Checkout</button></div></form>{% endif %}</div></section>'''),
 'pd-password': ('password', '''<section class="sec"><div class="wrap pad stack-l" style="text-align:center;align-items:center;min-height:70vh;justify-content:center"><img src="{{ 'pd-brand-logo-dark.png' | asset_url }}" alt="Performadog" style="width:240px;height:auto"><h1 class="d d-lg">New site coming soon</h1>
{% form 'storefront_password' %}<div class="row" style="gap:10px;justify-content:center"><input class="input" type="password" name="password" placeholder="Password" aria-label="Password" style="max-width:240px"><button class="btn btn-ember" type="submit">Enter</button></div>{% endform %}</div></section>'''),
}
for sec, (tpl, body) in SIMPLE.items():
    write(f'sections/{sec}.liquid', body + SCHEMA(sec[3:].title()))
    write(f'templates/{tpl}.json', TEMPLATE(sec))

ACCOUNT = {
 'login': '''<h1 class="d d-lg">Log in</h1>{% form 'customer_login', class: 'stack card', style: 'padding:28px' %}{{ form.errors | default_errors }}<label class="lbl" for="le">Email</label><input class="input" id="le" type="email" name="customer[email]" autocomplete="email" required><label class="lbl" for="lp">Password</label><input class="input" id="lp" type="password" name="customer[password]" autocomplete="current-password" required><button class="btn btn-ember" type="submit">Log in</button><a class="link" href="{{ routes.account_register_url }}">Create an account</a><a class="link" href="#recover">Forgot your password?</a>{% endform %}
<div id="recover">{% form 'recover_customer_password', class: 'stack card', style: 'padding:28px' %}{% if form.posted_successfully? %}<p class="notice">We have emailed you a reset link.</p>{% endif %}<h2 class="h3">Reset your password</h2><label class="lbl" for="re">Email</label><input class="input" id="re" type="email" name="email" required><button class="btn btn-line" type="submit">Send reset link</button>{% endform %}</div>''',
 'register': '''<h1 class="d d-lg">Create an account</h1>{% form 'create_customer', class: 'stack card', style: 'padding:28px' %}{{ form.errors | default_errors }}<label class="lbl" for="rf">First name</label><input class="input" id="rf" name="customer[first_name]" autocomplete="given-name"><label class="lbl" for="rl">Last name</label><input class="input" id="rl" name="customer[last_name]" autocomplete="family-name"><label class="lbl" for="rm">Email</label><input class="input" id="rm" type="email" name="customer[email]" autocomplete="email" required><label class="lbl" for="rp">Password</label><input class="input" id="rp" type="password" name="customer[password]" autocomplete="new-password" required><button class="btn btn-ember" type="submit">Create account</button>{% endform %}''',
 'account': '''<h1 class="d d-lg">Your account</h1><p class="muted">{{ customer.email }} · <a class="link" href="{{ routes.account_addresses_url }}">Addresses</a> · <a class="link" href="{{ routes.account_logout_url }}">Log out</a></p><h2 class="h2">Orders</h2>{% if customer.orders.size == 0 %}<p class="muted">No orders yet.</p><a class="btn btn-ember" href="/collections/all" style="align-self:flex-start">Shop the range</a>{% else %}<div class="tbl-wrap"><table class="tbl"><thead><tr><th>Order</th><th>Date</th><th>Status</th><th>Total</th></tr></thead><tbody>{% for order in customer.orders %}<tr><td><a href="{{ order.customer_url }}">{{ order.name }}</a></td><td>{{ order.created_at | date: "%-d %b %Y" }}</td><td>{{ order.fulfillment_status_label }}</td><td>{{ order.total_price | money }}</td></tr>{% endfor %}</tbody></table></div>{% endif %}''',
 'order': '''<h1 class="d d-lg">Order {{ order.name }}</h1><p class="muted">{{ order.created_at | date: "%-d %B %Y" }} · {{ order.fulfillment_status_label }}</p><div class="tbl-wrap"><table class="tbl"><thead><tr><th>Item</th><th>Qty</th><th>Total</th></tr></thead><tbody>{% for line in order.line_items %}<tr><td>{{ line.title }}</td><td>{{ line.quantity }}</td><td>{{ line.final_line_price | money }}</td></tr>{% endfor %}</tbody></table></div><p><b>Total: {{ order.total_price | money }}</b></p><a class="link" href="{{ routes.account_url }}">Back to your account</a>''',
 'addresses': '''<h1 class="d d-lg">Your addresses</h1>{% for address in customer.addresses %}<div class="card" style="padding:20px">{{ address | format_address }}</div>{% endfor %}{% form 'customer_address', customer.new_address, class: 'stack card', style: 'padding:28px' %}<h2 class="h3">Add an address</h2><label class="lbl" for="a1">Address</label><input class="input" id="a1" name="address[address1]" autocomplete="address-line1"><label class="lbl" for="a2">Suburb</label><input class="input" id="a2" name="address[city]" autocomplete="address-level2"><label class="lbl" for="a3">State</label><input class="input" id="a3" name="address[province]" autocomplete="address-level1"><label class="lbl" for="a4">Postcode</label><input class="input" id="a4" name="address[zip]" autocomplete="postal-code"><input type="hidden" name="address[country]" value="Australia"><button class="btn btn-ember" type="submit">Save address</button>{% endform %}<a class="link" href="{{ routes.account_url }}">Back to your account</a>''',
 'reset_password': '''<h1 class="d d-lg">Choose a new password</h1>{% form 'reset_customer_password', class: 'stack card', style: 'padding:28px' %}{{ form.errors | default_errors }}<label class="lbl" for="np">New password</label><input class="input" id="np" type="password" name="customer[password]" required><label class="lbl" for="nc">Confirm password</label><input class="input" id="nc" type="password" name="customer[password_confirmation]" required><button class="btn btn-ember" type="submit">Save password</button>{% endform %}''',
 'activate_account': '''<h1 class="d d-lg">Activate your account</h1>{% form 'activate_customer_password', class: 'stack card', style: 'padding:28px' %}{{ form.errors | default_errors }}<label class="lbl" for="ap">Password</label><input class="input" id="ap" type="password" name="customer[password]" required><label class="lbl" for="ac">Confirm password</label><input class="input" id="ac" type="password" name="customer[password_confirmation]" required><button class="btn btn-ember" type="submit">Activate</button>{% endform %}''',
}
for name, body in ACCOUNT.items():
    sec = 'pd-customers-' + name.replace('_', '-')
    write(f'sections/{sec}.liquid', f'<section class="sec"><div class="wrap pad"><div class="stack-l" style="max-width:560px">{body}</div></div></section>' + SCHEMA('Account'))
    write(f'templates/customers/{name}.json', TEMPLATE(sec))

# ---------- assets ----------
css = open(os.path.join(V3, 'assets', 'site.css')).read() + '\n' + open(os.path.join(V3, 'assets', 'glass.css')).read()
css += '\n[hidden]{display:none!important}\n.cart .ci img{object-fit:contain}\n.shopify-section{display:contents}\nmain .shopify-section{display:block}\n'
write('assets/pd.css', css)

js = open(os.path.join(V3, 'assets', 'site.js')).read()
a = js.index('/* ===== v2.1 store: cart, buy boxes, sticky ATC, steel sheen ===== */')
b = js.index('  var toastT;', a)
c0 = js.index('  function add(item) {', a)
c1 = js.index('  // Buy boxes', a)
NEW_CART = open(os.path.join(os.path.dirname(__file__), 'shopify_cart.js')).read()
js = js[:a] + '/* ===== store: Shopify cart, buy boxes, sticky ATC ===== */\n(function () {\n' + NEW_CART + js[b:c0] + js[c1:]
js = js.replace("var f = calcEl._food || { name: 'Ocean Fish', url: 'ocean-fish.html', price: 160 };", "var f = calcEl._food || { name: 'Ocean Fish', url: '/products/performadog-ocean-fish', price: 160 };")
js = re.sub(r"\n    var img = \{[^\n]*\n    add\(\{ id: f\.url\.replace\('\.html', ''\)[^\n]*\n", "\n    add({ id: f.url.split('/').pop(), size: '15 kg', price: f.price });\n", js)
js = re.sub(r"'([a-z0-9-]+)\.html'", lambda m: "'" + url_for(m.group(1)) + "'", js)
assert '.html' not in js.replace("'.html'", ''), [m for m in re.findall(r".{30}\.html.{10}", js)]
write('assets/pd.js', js)

for src, flat in assets_used.items():
    shutil.copyfile(os.path.join(V3, src), os.path.join(OUT, 'assets', flat))
shutil.copyfile(os.path.join(V3, 'assets/img/brand/logo-dark.png'), os.path.join(OUT, 'assets', 'pd-brand-logo-dark.png'))
shutil.copyfile(os.path.join(V3, 'assets/img/brand/logo-full.png'), os.path.join(OUT, 'assets', 'pd-brand-logo-full.png'))

# ---------- layout ----------
handles = ','.join(PRODUCTS.values())
LAYOUT = '''<!doctype html>
<html lang="{{ request.locale.iso_code }}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="canonical" href="{{ canonical_url }}">
<link rel="icon" type="image/png" href="{{ 'pd-brand-logo-full.png' | asset_url }}">
<title>{{ page_title }}{% unless page_title contains shop.name %} | {{ shop.name }}{% endunless %}</title>
{%- assign meta_desc = page_description | default: shop.description | default: 'Australian-made performance dog food, built by a working dog breeder and an animal nutritionist.' -%}
<meta name="description" content="{{ meta_desc | escape }}">
{% render 'meta-tags' %}
{% render 'structured-data' %}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;600;700&family=Barlow+Condensed:wght@600;700;800;900&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
{{ 'pd.css' | asset_url | stylesheet_tag }}
{{ content_for_header }}
</head>
<body class="glass template-{{ template.name }}">
<a class="sr" href="#MainContent">Skip to content</a>
{% section 'pd-header' %}
<main id="MainContent">
{{ content_for_layout }}
</main>
{% section 'pd-footer' %}
<script>
window.PD = { bundle: true, slugs: SLUGS_JSON, products: {
{%- assign pd_handles = 'HANDLES' | split: ',' -%}
{%- for h in pd_handles -%}{%- assign p = all_products[h] -%}
{{ h | json }}: { title: {{ p.title | json }}, variants: [{%- for v in p.variants -%}{ id: {{ v.id }}, title: {{ v.title | json }}, price: {{ v.price }}, available: {{ v.available }} }{%- unless forloop.last -%},{%- endunless -%}{%- endfor -%}], plans: [{%- for g in p.selling_plan_groups -%}{%- for sp in g.selling_plans -%}{ id: {{ sp.id }}, name: {{ sp.name | json }} },{%- endfor -%}{%- endfor -%}] }{%- unless forloop.last -%},{%- endunless -%}
{%- endfor -%}
} };
</script>
<script src="{{ 'pd.js' | asset_url }}" defer></script>
</body>
</html>
'''.replace('HANDLES', handles).replace('SLUGS_JSON', json.dumps(PRODUCTS))
write('layout/theme.liquid', LAYOUT)
write('layout/password.liquid', '''<!doctype html><html lang="{{ request.locale.iso_code }}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{{ shop.name }}</title>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;600;700&family=Barlow+Condensed:wght@600;700;800;900&display=swap" rel="stylesheet">{{ 'pd.css' | asset_url | stylesheet_tag }}{{ content_for_header }}</head><body class="glass">{{ content_for_layout }}</body></html>''')
print('sections', len(os.listdir(os.path.join(OUT, 'sections'))), 'snippets', len(os.listdir(os.path.join(OUT, 'snippets'))), 'assets', len(os.listdir(os.path.join(OUT, 'assets'))))
