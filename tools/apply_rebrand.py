import re, shutil

P = 'deploy-latest/_app/immutable/nodes/3.e1a11eab.js'
s = open(P, encoding='utf-8').read()
orig_len = len(s)


def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, f'expected {n} got {c} for {old[:70]!r}'
    s = s.replace(old, new)


def cut(start, end, new='', include_end=True):
    """Remove text from start marker through end marker (inclusive)."""
    global s
    i = s.find(start)
    assert i >= 0, f'start not found: {start[:60]!r}'
    j = s.find(end, i)
    assert j >= 0, f'end not found: {end[:60]!r}'
    j = j + (len(end) if include_end else 0)
    s = s[:i] + new + s[j:]


# 1. donation link -> user's own page
rep('https://www.buymeacoffee.com/openroads', 'https://www.buymeacoffee.com/arpitgoswami')

# 2. remove the whole Steam block from the About page and hide its empty section wrapper
i = s.find('be=`<div class="splash-body-wrapper svelte-1lrjs3m" style="color: var(--sr-secondary)">')
assert i > 0
j = s.find('upload that in the app.</div></div>`', i)
assert j > 0
j += len('upload that in the app.</div></div>`')
s = s[:i] + 'be=``' + s[j:]
rep('f(le,"class","splash-body-section splash-steam-bg svelte-1lrjs3m")',
    'f(le,"class","splash-body-section svelte-1lrjs3m"),oe(le,"display","none")')

# 3. drop the press-kit sentence (points at topograph.io/slowroads) from Background
cut('<div class="splash-body-text svelte-1lrjs3m">You can read a few more details on the <a href="https://topograph.io/slowroads"',
    '>press kit page here</a></div>')

# 4. roadmap: remove Steam-only entries
rep('>Post-release support and updates for the Steam version</div> <div class="splash-body-bullet svelte-1lrjs3m">Rain and dynamic weather (Steam feature)</div> <div class="splash-body-bullet svelte-1lrjs3m">Time-of-day cycle controls (Steam feature)</div> <div class="splash-body-bullet svelte-1lrjs3m">Web version 2.5 upgrades, e.g. new UI and improved graphics (will not include Steam-exclusive features)</div>',
    '>Rain and dynamic weather</div> <div class="splash-body-bullet svelte-1lrjs3m">Time-of-day cycle controls</div> <div class="splash-body-bullet svelte-1lrjs3m">Web version 2.5 upgrades, e.g. new UI and improved graphics</div>')
rep('>Gradual development of both the Steam and Web version in parallel', '>Gradual development of the web version')

# 5. roadmap closing line: drop the slowroads Bluesky link
cut(' or <a class="splash-body-link svelte-1lrjs3m" href="https://bsky.app/profile/slowroads.io" target="_blank" rel="noopener noreferrer">follow slowroads.io on Bluesky</a>', '</a>')

# 6. contact: rebuild the whole block with Discord only
i = s.find('ht=`<div class="splash-body-wrapper svelte-1lrjs3m"><div class="splash-body-header svelte-1lrjs3m">Contact</div>')
assert i > 0
j = s.find('`,ut,Ot,Bt=', i)
assert j > 0
contact = ('ht=`<div class="splash-body-wrapper svelte-1lrjs3m"><div class="splash-body-header svelte-1lrjs3m">Contact</div> '
           '<div class="splash-body-text svelte-1lrjs3m" style="text-align:center; user-select: default;">Discord'
           '<br/> <span style="font-size: 1.2rem; font-weight: 400; color: var(--sr-white)">'
           '<a class="splash-body-link svelte-1lrjs3m" href="https://discord.gg/TNf9bBrZmR" target="_blank" rel="noopener noreferrer">Join the server here</a>'
           '</span></div></div>')
s = s[:i] + contact + s[j:]

# 7. footer smallprint: open roads + privacy policy only
i = s.find('V=`from <a class="splash-smallprint-link svelte-1lrjs3m" href="https://topograph.io"')
assert i > 0
j = s.find('`,z,M,N,G,se=', i)
assert j > 0
footer = ('V=`<a class="splash-smallprint-link svelte-1lrjs3m" href="https://openroads-7h8ykz.freebuff.site" target="_blank" rel="noopener noreferrer">open roads</a> © 2026'
          ' <span style="margin: 0 0.5rem;">·</span> <a class="splash-smallprint-link svelte-1lrjs3m" href="/privacy" target="_blank" rel="noopener noreferrer">privacy policy</a>')
s = s[:i] + footer + s[j:]

# 8. remove the "Prefer the old version? old.slowroads.io" badge
i = s.find("function Xh(s){let e,t='<span style=\"font-size: 1.2rem; color: var(--sr-primary)\">Prefer the old version?")
assert i > 0
j = s.find("',i,r;return", i)
assert j > 0
s = s[:i] + "function Xh(s){let e,t=''" + s[j:]
rep('f(e,"class","splash-old svelte-1lrjs3m")', 'f(e,"class","splash-old svelte-1lrjs3m"),oe(e,"display","none")')

# 9. remove the splash "Now on Steam" button
cut(' <a target="_blank" rel="noopener noreferrer" href="https://store.steampowered.com/app/3431300/Slow_Roads/" alt="" class="splash-main-button svelte-1lrjs3m">',
    'Now on Steam</a>')

# 10. embed overlay text
rep('Play the original ad-free on <a class="ui-mb-a svelte-bgj4yc" href="https://slowroads.io">slowroads.io</a>',
    'Play open roads at <a class="ui-mb-a svelte-bgj4yc" href="https://openroads-7h8ykz.freebuff.site">openroads</a>')

open(P, 'w', encoding='utf-8').write(s)
print('nodes/3 written, delta', len(s) - orig_len)

# ---- privacy policy page ----
Q = 'deploy-latest/_app/immutable/nodes/10.58b9140b.js'
t = open(Q, encoding='utf-8').read()


def trep(old, new, n=1):
    global t
    c = t.count(old)
    assert c == n, f'privacy: expected {n} got {c} for {old[:70]!r}'
    t = t.replace(old, new)

trep('principally distributed online as a web game at slowroads.io', 'principally distributed online as a web game at open roads')
# drop the Steam privacy sentence
i = t.find('The full version of the game available on Steam is covered by a separate privacy policy available at')
assert i > 0
j = t.find('</a>.', i) + len('</a>.')
t = t[:i] + t[j:]
trep('The official domain for Open Roads is <strong class="svelte-1bejkdu">slowroads.io</strong>',
     'The official home of Open Roads is <strong class="svelte-1bejkdu">open roads</strong>')
trep('Any websites embedding slowroads.io', 'Any websites embedding open roads')
trep('please contact <strong class="svelte-1bejkdu">hello@slowroads.io</strong>',
     'please reach out in the Discord server')
trep('Back to slowroads.io', 'Back to Open Roads')
open(Q, 'w', encoding='utf-8').write(t)
print('nodes/10 written')

# ---- bump service worker cache revision so the new logo is picked up ----
W = 'deploy-latest/service-worker.js'
w = open(W, encoding='utf-8').read()
assert w.count('l="1796165822294"') == 1
w = w.replace('l="1796165822294"', 'l="1796165822999"')
open(W, 'w', encoding='utf-8').write(w)
print('service worker bumped')
