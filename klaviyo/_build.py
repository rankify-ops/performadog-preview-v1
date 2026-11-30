"""Builds the Performadog Klaviyo emails as standalone HTML (table layout, inline styles).
Run: python3 klaviyo/_build.py  -> writes klaviyo/<flow>/<nn>-<slug>.html and klaviyo/index.html
Klaviyo tags ({{ }} / {% %}) are left intact for Klaviyo to fill in."""
import os, html
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IMG_BASE = 'https://rankify-ops.github.io/performadog-preview-v1/klaviyo/img/'  # swap for Klaviyo/Shopify-hosted images at launch
SITE = 'https://www.performadog.com.au'
os.makedirs(os.path.join(HERE, 'img'), exist_ok=True)

# email-safe images (no webp: Outlook can't show it)
SRC = {'logo.png': 'v2/assets/img/brand/logo-dark.png', 'hero.jpg': 'v2/assets/img/real/hero-aframe.jpg', 'range.jpg': 'v2/assets/img/real/range.jpg',
       'kern.jpg': 'v2/assets/img/real/kris-kern-caesar.jpg', 'tracking.jpg': 'v2/assets/img/real/gsd-tracking.jpg', 'tug.jpg': 'v2/assets/img/real/gsd-down-tug.jpg',
       'turkey.png': 'v2/assets/img/product/performa_GFturkey_lamb-cut.webp', 'ocean.png': 'v2/assets/img/product/performa_GF_ocean-fish-cut.webp',
       'puppy.png': 'v2/assets/img/product/01_Performadog_Puppy-Single-cut.webp', 'purple.png': 'v2/assets/img/product/purple_boost_3-cut.webp'}
for out, src in SRC.items():
    im = Image.open(os.path.join(ROOT, src))
    if out.endswith('.jpg'):
        im = im.convert('RGB')
        if im.height > im.width:
            top = int((im.height - im.width) * 0.38); im = im.crop((0, top, im.width, top + im.width))
        im.thumbnail((1200, 1200)); im.save(os.path.join(HERE, 'img', out), quality=82)
    else:
        im.thumbnail((700, 700)); im.save(os.path.join(HERE, 'img', out))

INK, MUTED, CREAM, CARD, EMBER, AMBER, HAIR = '#1a1714', '#5e584f', '#f2e8d8', '#fffaf2', '#cc3a17', '#f4a21c', '#e6dccb'
FONT = "Arial, Helvetica, sans-serif"
HEAD = "'Arial Black', 'Arial Bold', Arial, Helvetica, sans-serif"


def btn(label, url):
    return f'''<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin:8px 0 4px"><tr><td align="center" bgcolor="{EMBER}" style="border-radius:999px;background:linear-gradient(90deg,#d9302b,#ee7a1f)">
<a href="{url}" style="display:inline-block;padding:16px 34px;font-family:{FONT};font-size:16px;font-weight:bold;color:#ffffff;text-decoration:none;border-radius:999px">{label}</a></td></tr></table>'''


def p(t):
    return f'<p style="margin:0 0 16px;font-family:{FONT};font-size:16px;line-height:1.6;color:{INK}">{t}</p>'


def h2(t):
    return f'<h2 style="margin:26px 0 10px;font-family:{FONT};font-size:20px;line-height:1.3;color:{INK}">{t}</h2>'


def ticks(items):
    rows = ''.join(f'<tr><td valign="top" style="padding:0 10px 10px 0;font-family:{FONT};font-size:16px;color:{EMBER};font-weight:bold">&#10003;</td><td style="padding:0 0 10px;font-family:{FONT};font-size:16px;line-height:1.5;color:{INK}">{i}</td></tr>' for i in items)
    return f'<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin:4px 0 14px">{rows}</table>'


def stats(items):
    w = 100 // len(items)
    tds = ''.join(f'<td width="{w}%" valign="top" style="padding:14px 8px;border-top:3px solid {EMBER}"><div style="font-family:{HEAD};font-size:28px;line-height:1;color:{EMBER}">{n}</div><div style="font-family:{FONT};font-size:13px;line-height:1.4;color:{MUTED};padding-top:6px">{t}</div></td>' for n, t in items)
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:10px 0 20px"><tr>{tds}</tr></table>'


def quote(q, who):
    return f'''<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:10px 0 22px"><tr><td style="border-left:4px solid {EMBER};padding:6px 0 6px 18px">
<div style="font-family:{FONT};font-size:14px;color:{AMBER};letter-spacing:2px">&#9733;&#9733;&#9733;&#9733;&#9733;</div>
<div style="font-family:{FONT};font-size:19px;line-height:1.4;font-weight:bold;color:{INK};padding:6px 0">&ldquo;{q}&rdquo;</div>
<div style="font-family:{FONT};font-size:14px;color:{MUTED}">{who}</div></td></tr></table>'''


def product(img, name, line, price, url, cta='View product'):
    return f'''<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:8px 0 18px;background:{CREAM};border-radius:16px"><tr>
<td width="150" align="center" style="padding:16px"><a href="{url}"><img src="{IMG_BASE}{img}" width="118" alt="{html.escape(name)}" style="display:block;border:0;max-width:118px;height:auto"></a></td>
<td style="padding:16px 16px 16px 0"><div style="font-family:{FONT};font-size:18px;font-weight:bold;color:{INK}">{name}</div>
<div style="font-family:{FONT};font-size:14px;line-height:1.5;color:{MUTED};padding:4px 0 8px">{line}</div>
<div style="font-family:{FONT};font-size:16px;font-weight:bold;color:{INK};padding-bottom:10px">{price}</div>
<a href="{url}" style="font-family:{FONT};font-size:15px;font-weight:bold;color:{EMBER};text-decoration:underline">{cta} &rarr;</a></td></tr></table>'''


TRUST = f'''<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:18px 0 0;border-top:1px solid {HAIR}"><tr>
<td width="33%" align="center" style="padding:16px 6px;font-family:{FONT};font-size:13px;line-height:1.4;color:{MUTED}"><b style="color:{INK}">Not eaten? Money back</b><br>on your first bag</td>
<td width="34%" align="center" style="padding:16px 6px;font-family:{FONT};font-size:13px;line-height:1.4;color:{MUTED}"><b style="color:{INK}">Free metro delivery</b><br>on orders over $150</td>
<td width="33%" align="center" style="padding:16px 6px;font-family:{FONT};font-size:13px;line-height:1.4;color:{MUTED}"><b style="color:{INK}">Australian made</b><br>97.2% Aussie ingredients</td></tr></table>'''

# Klaviyo dynamic blocks
CART_ITEMS = f'''{{% for item in event.extra.line_items %}}
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:8px 0;background:{CREAM};border-radius:16px"><tr>
<td width="120" align="center" style="padding:14px"><img src="{{{{ item.product.images.0.src }}}}" width="92" alt="{{{{ item.product.title }}}}" style="display:block;border:0;max-width:92px;height:auto"></td>
<td style="padding:14px 14px 14px 0;font-family:{FONT}"><div style="font-size:17px;font-weight:bold;color:{INK}">{{{{ item.product.title }}}}</div>
<div style="font-size:14px;color:{MUTED};padding-top:4px">{{{{ item.variant_title }}}} &middot; Qty {{{{ item.quantity|floatformat:0 }}}}</div>
<div style="font-size:16px;font-weight:bold;color:{INK};padding-top:6px">${{{{ item.line_price|floatformat:2 }}}}</div></td></tr></table>
{{% endfor %}}'''
VIEWED = f'''<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:8px 0 18px;background:{CREAM};border-radius:16px"><tr>
<td width="150" align="center" style="padding:16px"><a href="{{{{ event.URL }}}}"><img src="{{{{ event.ImageURL }}}}" width="118" alt="{{{{ event.Name }}}}" style="display:block;border:0;max-width:118px;height:auto"></a></td>
<td style="padding:16px 16px 16px 0;font-family:{FONT}"><div style="font-size:18px;font-weight:bold;color:{INK}">{{{{ event.Name }}}}</div>
<div style="font-size:16px;font-weight:bold;color:{INK};padding:6px 0 10px">From ${{{{ event.Price|floatformat:2 }}}}</div>
<a href="{{{{ event.URL }}}}" style="font-size:15px;font-weight:bold;color:{EMBER};text-decoration:underline">View product &rarr;</a></td></tr></table>'''

HI = "Hi {{ first_name|default:'there' }},"
P_TURKEY = product('turkey.png', 'Turkey Grain Free', 'Adult dogs. Turkey and lamb, no chicken. The one most working dogs are on.', 'From $48', f'{SITE}/products/turkey-grain-free')
P_OCEAN = product('ocean.png', 'Ocean Fish', 'Adult dogs. Wild-caught fish for skin, coat and sensitive stomachs.', 'From $48 &middot; from $1.92 a day', f'{SITE}/products/ocean-fish')
P_PUPPY = product('puppy.png', 'Puppy Lamb &amp; Fish', 'For growing pups, from weaning to 12 months.', 'From $48', f'{SITE}/products/puppy-lamb-and-fish')
P_PURPLE = product('purple.png', 'Purple Boost', 'Purple carrot, a 9-strain probiotic and a prebiotic. One scoop a day over the food.', 'From $43', f'{SITE}/products/purple-boost')


def render(subject, preheader, hero, headline, body, footer_note=''):
    hero_html = f'<tr><td><img src="{IMG_BASE}{hero}" width="600" alt="" style="display:block;width:100%;max-width:600px;height:auto;border:0"></td></tr>' if hero else ''
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="x-apple-disable-message-reformatting">
<title>{html.escape(subject)}</title>
<style>@media (max-width:620px){{.wrap{{width:100%!important}}.pad{{padding:26px 20px!important}}.h1{{font-size:30px!important}}}}a{{color:{EMBER}}}</style></head>
<body style="margin:0;padding:0;background:{CREAM}">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;color:{CREAM}">{preheader}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{CREAM}"><tr><td align="center" style="padding:24px 12px">
<table role="presentation" class="wrap" width="600" cellpadding="0" cellspacing="0" border="0" style="width:600px;max-width:600px;background:{CARD};border-radius:20px;overflow:hidden">
<tr><td align="center" style="padding:22px 20px 18px;border-bottom:3px solid {EMBER}"><a href="{SITE}"><img src="{IMG_BASE}logo.png" width="190" alt="Performadog" style="display:block;border:0;width:190px;height:auto"></a></td></tr>
{hero_html}
<tr><td class="pad" style="padding:34px 40px 30px">
<h1 class="h1" style="margin:0 0 18px;font-family:{HEAD};font-size:34px;line-height:1.08;text-transform:uppercase;color:{INK}">{headline}</h1>
{body}
{TRUST}
</td></tr>
<tr><td style="padding:22px 40px 28px;background:#1c1915;font-family:{FONT};font-size:12px;line-height:1.6;color:#c9c0b3" align="center">
{footer_note + '<br><br>' if footer_note else ''}Performadog &middot; Australian made and owned<br>{{{{ organization.full_address }}}}<br>
Questions? Call 0422 636 489 or email <a href="mailto:service@performadog.com.au" style="color:#f1ebe1">service@performadog.com.au</a><br><br>
{{% unsubscribe 'Unsubscribe' %}} &middot; <a href="{{% manage_preferences_link %}}" style="color:#f1ebe1">Manage preferences</a></td></tr>
</table></td></tr></table></body></html>'''


S = f'{SITE}/collections/all'
FLOWS = [
 dict(key='01-welcome', name='Welcome series', trigger='Subscribes to the newsletter list (footer form, pop-up). Skip anyone who has already ordered.', goal='First order', emails=[
  dict(slug='welcome', when='Immediately', subject='Welcome to Performadog', pre='Dog food built by a working dog breeder and an animal nutritionist.', hero='hero.jpg', head='Bred &amp; fed for performance',
       body=p(HI) + p('Thanks for joining us. Performadog is Australian-made dog food, developed with animal nutritionist Bill Wiadrowski and proven in a working dog kennel before it ever went in a bag.') + p('It started with a simple problem: we could not find a food good enough for our own dogs. So we built one. Since 2015 it has been fed to sport dogs, detection dogs and family dogs across Australia.') + ticks(['97.2% Australian ingredients', 'No chicken, no cheap fillers', 'From as little as <b>$1.92 a day</b>']) + btn('Shop the range', S) + p('Over the next week we will show you the proof behind it, and help you pick the right food for your dog.')),
  dict(slug='the-proof', when='Day 2', subject='Do not take our word for it', pre='Vet blood results, and the highest title in working dog sport.', hero='kern.jpg', head='The proof is in the dogs',
       body=p(HI) + p('Anyone can say their food is premium. Here is what Performadog has actually done.') + h2('Before and after, in the bloodwork') + p("Josh Costanzo's working-line German Shepherd was blood tested by his vet at 3 months, 1 year and 3 years. After the first test he switched to Performadog.") + stats([('0/8', 'marker groups optimal before'), ('8/8', 'optimal on Performadog'), ('3 yrs', 'of vet results')]) + btn('See the blood results', f'{SITE}/pages/case-study') + h2('The highest title in working dog sport') + p('Caesar, a Von Forell Dobermann handled by Dr Michael Kern, earned his IGP 3. He was the first Dobermann in Australia to reach it since the late 1980s.') + quote('Performadog has been an essential part of our success.', 'Dr Michael Kern, handler of Caesar')),
  dict(slug='which-food', when='Day 4', subject='Which food is right for your dog?', pre='Four questions and you will know what to feed and how much.', hero='range.jpg', head='Take out the guesswork',
       body=p(HI) + p('Every dog is different. Our feeding calculator asks four quick questions and tells you which food suits your dog, how much to feed a day, how long a bag lasts and what it costs.') + btn('Find my dog\'s food', f'{SITE}/pages/feeding-guide') + h2('The range') + P_TURKEY + P_OCEAN + P_PUPPY + P_PURPLE),
  dict(slug='try-it', when='Day 7', subject='Try it. If your dog will not eat it, send it back.', pre='A trial bag from $48, backed by our palatability guarantee.', hero='tug.jpg', head='Try a bag, risk free',
       body=p(HI) + p('The easiest way to see what Performadog does is to feed it. Start with a 2.5 kg trial bag from $48.') + p('If your dog will not eat their first bag, send it back with less than a third used and we will refund you. Return postage is on you.') + quote('Their muscular development is extraordinary as is their stamina.', 'Tony Fazzolari, Rottweiler and American Bulldog owner') + btn('Shop trial bags', S)),
 ]),
 dict(key='02-abandoned-checkout', name='Abandoned checkout', trigger='Started Checkout, has not placed an order since. Exit if they order.', goal='Recover the order', emails=[
  dict(slug='reminder', when='1 hour', subject='You left something behind', pre='Your cart is saved and ready when you are.', hero=None, head='Your cart is waiting',
       body=p(HI) + p('You were part way through an order. We have saved it for you.') + CART_ITEMS + btn('Finish my order', '{{ event.extra.checkout_url }}')),
  dict(slug='questions', when='24 hours', subject='Any questions before you order?', pre='Guarantee, delivery and how much to feed.', hero=None, head='Still thinking it over?',
       body=p(HI) + p('Fair enough. Changing your dog\'s food is a real decision. Here is what most people want to know first.') + ticks(['<b>What if my dog will not eat it?</b> Send your first bag back with less than a third used and we refund you.', '<b>What does delivery cost?</b> Free to metro areas on orders over $150. Regional freight is shown before you pay.', '<b>How long does a bag last?</b> A 15 kg bag feeds a 30 kg adult dog for around 12 weeks.']) + CART_ITEMS + btn('Finish my order', '{{ event.extra.checkout_url }}') + p('Rather talk to a person? Call Tonia on 0422 636 489.')),
  dict(slug='last-nudge', when='72 hours', subject='Still keen? Your cart is about to clear', pre='What owners say after making the switch.', hero=None, head='Last reminder',
       body=p(HI) + p('We will stop holding your cart soon, so this is the last reminder from us.') + quote('His energy is consistent, his focus razor-sharp, and his recovery fast. His digestion is clean, and he is excited at every meal.', 'Josh Costanzo, German Shepherd owner') + CART_ITEMS + btn('Finish my order', '{{ event.extra.checkout_url }}')),
 ]),
 dict(key='03-browse-abandonment', name='Browse abandonment', trigger='Viewed Product, no Started Checkout or order in the next 2 hours. Limit to once every 14 days per person.', goal='Bring them back to the product', emails=[
  dict(slug='still-looking', when='2 hours', subject='Still looking at this?', pre='Here is why owners pick it.', hero=None, head='Take another look',
       body=p(HI) + p('You were looking at this earlier:') + VIEWED + ticks(['Developed with an animal nutritionist', '97.2% Australian ingredients, no chicken', 'Money back if your dog will not eat their first bag']) + btn('View product', '{{ event.URL }}') + p('Not sure it is the right one? <a href="' + SITE + '/pages/feeding-guide">The feeding calculator</a> will tell you in four questions.')),
 ]),
 dict(key='04-post-purchase', name='Post-purchase (first order)', trigger='Placed Order, first order only.', goal='A good first month, then a second order', emails=[
  dict(slug='thank-you-switch-guide', when='Immediately', subject='Thanks for your order. Here is how to switch.', pre='Change food gradually over ten days for the best start.', hero='range.jpg', head='Welcome to the pack',
       body=p(HI) + p('Thank you for your order. We pack and send within 24 hours, and you will get tracking by email.') + h2('How to switch foods') + p('Change over gradually so your dog\'s gut can adjust:') + ticks(['<b>Day 1:</b> about 10% Performadog, 90% old food', '<b>Each day after:</b> add another 10% Performadog', '<b>Day 10:</b> all Performadog', 'Split the daily amount into a morning and an evening feed']) + p('Performadog is nutrient dense, so most dogs need less of it than their old food. Check the feeding table on the bag, or use the calculator.') + btn('Work out my dog\'s amount', f'{SITE}/pages/feeding-guide')),
  dict(slug='how-is-it-going', when='Day 6', subject='How is the switch going?', pre='What to expect in the first few weeks.', hero='tracking.jpg', head='What to expect',
       body=p(HI) + p('Your dog should be a few days into Performadog by now. Here is what owners usually notice in the first few weeks:') + ticks(['Smaller, firmer stools', 'A shinier coat', 'Steady energy through the day', 'A dog that is keen at every meal']) + p('Every dog is different, so give it a few weeks. If anything does not look right, or you have a question about how much to feed, call Tonia on 0422 636 489 or just reply to this email.') + btn('Feeding guide', f'{SITE}/pages/feeding-guide')),
  dict(slug='review-request', when='Day 21', subject='How is your dog going on Performadog?', pre='Two minutes to tell other owners what you have seen.', hero=None, head='Tell us how it is going',
       body=p(HI) + p('Your dog has been on Performadog for about three weeks. We would love to hear what you have noticed.') + p('Your review helps other owners decide, and it helps us keep getting better.') + btn('Leave a review', f'{SITE}/pages/reviews') + p('Got a photo or a video of your dog? Reply to this email and send it through. We feature customer dogs on the site.')),
  dict(slug='subscribe-and-save', when='Day 28', subject='Never run out. Save 5% on every bag.', pre='Subscribe and get free metro delivery on every order.', hero='range.jpg', head='Subscribe and save 5%',
       body=p(HI) + p('If Performadog is working for your dog, a subscription makes it easier and cheaper.') + ticks(['<b>5% off every bag</b>, every order', '<b>Free metro delivery</b> on every subscription order', 'Delivered every 2, 4, 6 or 8 weeks, timed to how much your dog eats', 'Skip, pause or cancel online anytime']) + btn('Start my subscription', S)),
 ]),
 dict(key='05-replenishment', name='Replenishment (running low)', trigger='Placed Order, one-time purchase (not a subscription). Delay by bag size: 2.5 kg = 12 days, 9 kg = 40 days, 15 kg = 65 days. Exit if they reorder.', goal='Reorder before the bag runs out', emails=[
  dict(slug='running-low', when='At about 80% of the bag', subject='Running low on Performadog?', pre='Reorder now and it arrives before the bag is empty.', hero=None, head='Time to reorder?',
       body=p(HI) + p('By our maths your bag is getting low. Order now and the next one arrives before you run out.') + btn('Reorder now', S) + p('We send within 24 hours. Metro delivery is free on orders over $150.')),
  dict(slug='never-run-out', when='7 days later', subject='Do not get caught with an empty bag', pre='Subscribe, save 5% and stop thinking about it.', hero=None, head='Never run out again',
       body=p(HI) + p('Switching foods because the bag ran out is rough on your dog\'s gut. A subscription sorts that out for good.') + ticks(['5% off every bag', 'Free metro delivery on every order', 'Skip, pause or cancel anytime']) + btn('Subscribe and save', S) + p('Prefer to order as you go? <a href="' + S + '">Reorder here</a>.')),
 ]),
 dict(key='06-trial-to-full-bag', name='Trial bag to full bag', trigger='Placed Order containing only a 2.5 kg bag. Exit if they order again.', goal='Move from trial bag to 9 or 15 kg', emails=[
  dict(slug='ready-for-the-big-bag', when='Day 10', subject='Trial bag nearly done?', pre='The bigger bags work out far cheaper per day.', hero=None, head='Ready for the big bag?',
       body=p(HI) + p('Your trial bag should be nearly finished. If your dog is doing well on it, the bigger bags are much better value.') + stats([('$1.92', 'a day on a 15 kg bag of Ocean Fish, 30 kg dog'), ('12 wks', 'a 15 kg bag lasts a 30 kg dog'), ('Free', 'metro delivery over $150')]) + P_TURKEY + P_OCEAN + btn('Shop full-size bags', S)),
 ]),
 dict(key='07-purple-boost-cross-sell', name='Purple Boost cross-sell', trigger='Placed Order for dog food twice, has never ordered Purple Boost.', goal='Add Purple Boost via the bundle', emails=[
  dict(slug='bundle', when='14 days after 2nd order', subject='Save 10% when you add Purple Boost', pre='Gut health and recovery, one scoop a day.', hero=None, head='Add Purple Boost, save 10%',
       body=p(HI) + p('Purple Boost is our daily topper: purple carrot, a 9-strain probiotic and a prebiotic. One scoop over the food each day.') + P_PURPLE + p('<b>Bundle and save 10%.</b> Add a 1 kg tub of Purple Boost to any bag of Performadog and you save 10% on both.') + btn('Build my bundle', f'{SITE}/products/purple-boost')),
 ]),
 dict(key='08-puppy-to-adult', name='Puppy to adult', trigger='First order of Puppy Lamb & Fish + 6 months. Exit if they have bought an adult food.', goal='Move puppy buyers to an adult food', emails=[
  dict(slug='growing-up', when='6 months after first puppy order', subject='Your pup is growing up', pre='When and how to move to an adult food.', hero='tug.jpg', head='Time for adult food?',
       body=p(HI) + p('Most dogs are ready to move from puppy food to an adult food at around 12 months. Large breeds can take a little longer.') + p('When the time comes, switch gradually over ten days, the same way you started.') + P_TURKEY + P_OCEAN + btn('Find the right adult food', f'{SITE}/pages/feeding-guide')),
 ]),
 dict(key='09-winback', name='Win-back', trigger='Has ordered before, no order in 120 days, not an active subscriber.', goal='Bring lapsed customers back', emails=[
  dict(slug='we-miss-your-dog', when='Day 120', subject='It has been a while', pre='Here is what is new at Performadog.', hero='hero.jpg', head='How is your dog going?',
       body=p(HI) + p('It has been a few months since your last order, so we wanted to check in.') + p('A few things have changed since then:') + ticks(['A new website that is easier to order from', 'Subscribe and save 5%, with free metro delivery on every order', '10% off when you bundle any bag with a Purple Boost 1 kg tub']) + btn('Shop the range', S)),
  dict(slug='anything-we-can-fix', when='Day 135', subject='Was it something we did?', pre='If something was not right, we would like to fix it.', hero=None, head='Tell us straight',
       body=p(HI) + p('If Performadog did not work out for your dog, or something went wrong with an order, we would like to know. Just reply to this email. A real person reads every one.') + p('And if you simply ran out and have not got around to it:') + btn('Reorder in a minute', S)),
 ]),
 dict(key='10-subscription', name='Subscription reminder', trigger='Sent from the subscription app (upcoming charge event), 3 days before the next order.', goal='Fewer surprise charges and cancellations', emails=[
  dict(slug='upcoming-order', when='3 days before each order', subject='Your next bag ships in 3 days', pre='Need to skip, pause or change it? You have time.', hero=None, head='Your next order is coming up',
       body=p(HI) + p('Your next Performadog order will be charged and sent in 3 days.') + p('Still got plenty left, or want to change food or bag size? You can skip, pause or edit your order online.') + btn('Manage my subscription', f'{SITE}/account') + p('Nothing to change? You are all set. We will email your tracking when it ships.')),
 ]),
 dict(key='11-relaunch-campaign', name='Relaunch campaign (existing email list)', trigger='One-off campaign to Kris\'s existing list once the new site is live. Only people who are customers or opted in.', goal='Announce the new site and reactivate the list', emails=[
  dict(slug='new-site', when='Launch day', subject='The new Performadog is here', pre='A new site, subscriptions and the proof behind the food.', hero='hero.jpg', head='Same food. New home.',
       body=p(HI) + p('We have rebuilt the Performadog website from the ground up, and it is live now.') + ticks(['<b>Easier ordering</b> with a feeding calculator that tells you which food and how much', '<b>Subscribe and save 5%</b> with free metro delivery on every order', '<b>Bundle with Purple Boost</b> and save 10%', '<b>The proof:</b> vet blood results and the dogs behind the food']) + btn('See the new site', SITE) + p('Thanks for backing us. A lot of you have been feeding Performadog for years, and it means a great deal.')),
  dict(slug='new-site-reminder', when='4 days later, to non-openers', subject='Have you seen the new Performadog yet?', pre='Subscriptions, bundles and vet blood results.', hero='range.jpg', head='In case you missed it',
       body=p(HI) + p('The new Performadog site is live. The quickest way to see what is new:') + ticks(['<a href="' + SITE + '/pages/case-study">Before and after, in the bloodwork</a>', '<a href="' + SITE + '/pages/feeding-guide">The feeding calculator</a>', '<a href="' + S + '">Subscribe and save 5%</a>']) + btn('Shop the range', S)),
 ]),
]

index_rows = ''
count = 0
for fl in FLOWS:
    os.makedirs(os.path.join(HERE, fl['key']), exist_ok=True)
    links = ''
    for i, e in enumerate(fl['emails'], 1):
        fn = f"{i:02d}-{e['slug']}.html"
        open(os.path.join(HERE, fl['key'], fn), 'w').write(render(e['subject'], e['pre'], e['hero'], e['head'], e['body']))
        links += f'<li><a href="{fl["key"]}/{fn}"><b>{html.escape(e["subject"])}</b></a><span>{e["when"]} · preview text: {html.escape(e["pre"])}</span></li>'
        count += 1
    index_rows += f'<section><h2>{fl["name"]}</h2><p><b>Trigger:</b> {html.escape(fl["trigger"])}<br><b>Goal:</b> {fl["goal"]}</p><ol>{links}</ol></section>'
open(os.path.join(HERE, 'index.html'), 'w').write(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Performadog Klaviyo emails</title>
<style>body{{font-family:system-ui,Arial,sans-serif;background:#f2e8d8;color:#1a1714;margin:0;padding:24px 16px}}main{{max-width:760px;margin:0 auto}}h1{{font-size:28px}}section{{background:#fffaf2;border-radius:16px;padding:20px 22px;margin:14px 0}}h2{{margin:0 0 6px;font-size:19px}}p{{color:#5e584f;font-size:14px;line-height:1.5;margin:0 0 10px}}ol{{margin:0;padding-left:20px}}li{{margin:8px 0}}li span{{display:block;color:#5e584f;font-size:13px}}a{{color:#cc3a17}}</style></head>
<body><main><h1>Performadog Klaviyo emails</h1><p>{count} emails across {len(FLOWS)} flows. Click any email to preview it.</p>{index_rows}</main></body></html>''')
print(count, 'emails,', len(FLOWS), 'flows')
