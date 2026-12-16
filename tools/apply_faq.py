P = 'deploy-latest/_app/immutable/nodes/3.e1a11eab.js'
s = open(P, encoding='utf-8').read()


def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, f'expected {n} got {c}: {old[:80]!r}'
    s = s.replace(old, new)


# ---- FAQ: remove Steam / slowroads references ----
rep('"Yes! The Steam version will have extra features and higher-quality assets, but the web version will remain freely available and continue to get the same core updates."',
    '"Yes! The web version is completely free and will continue to get new content and improvements."')

rep('{q:"Can I transfer my progress from the web version to the Steam version?",a:"Not currently, but I\'m hoping to work out a convenient way to do this in future."},',
    '')

rep('The Open Roads property is owned by my independent, solo-owned company, Topograph Interactive Ltd, for the purpose of publishing via Steam.',
    'The Open Roads property is owned by my independent, solo-owned company, Topograph Interactive Ltd.')

rep('If you\'d like to support me, aside from wishlisting/purchasing the Steam version you can also pay an optional price for the Web Edition on itch.io',
    'If you\'d like to support me, you can pay an optional price for the Web Edition on itch.io')

rep('Yes, I\'ve run multiple community rally events over the past few winters - check out driftmas.slowroads.io. I may bring more competitive modes in future, especially to the Steam version.',
    'Yes, I\'ve run multiple community rally events over the past few winters, and I may bring more competitive modes in future.')

rep('That said, combustion engines are a highly-requested feature, so are available as an option in the Steam version.',
    'That said, combustion engines are a highly-requested feature, so I may add them as an option in future.')

rep('"The Steam version has a player for local files and radio streams, and I can likely support radio streams in the web version eventually too - but I can\'t estimate when.',
    '"I can likely support local files and radio streams in the web version eventually - but I can\'t estimate when.')

rep('but I may look into supporting mods for the Steam version in future.', 'but I may look into supporting mods in future.')

rep('{q:"I miss the old open roads - is there a way to still play it?",a:"Yes, it\'s still live at old.slowroads.io"},', '')

rep('It will link to the specific version on slowroads-io.pages.dev. You may receive a warning from your browser about navigating to this page, but it is safe to do so.',
    'It will open that version of the game.')

# ---- splash: disable the Steam promo card ----
rep('bt=!s[4]&&s[7]&&ho()', 'bt=!1')
rep('!s[4]&&s[7]?bt||(bt=ho(),bt.c(),bt.m(i,J)):bt&&(bt.d(1),bt=null)', 'bt&&(bt.d(1),bt=null)')

open(P, 'w', encoding='utf-8').write(s)
print('FAQ + promo done')
