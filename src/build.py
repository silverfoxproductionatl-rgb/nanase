# -*- coding: utf-8 -*-
import os, sys, shutil, hashlib, json, html, zlib
sys.path.insert(0, os.path.dirname(__file__))
from data import *

SRC = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/nanase"
BASE = "https://silverfoxproductionatl-rgb.github.io/nanase/"
e = html.escape

PAGES = [("top", ""), ("news", "news/"), ("live", "live/"), ("disco", "discography/"), ("profile", "profile/"), ("contact", "contact/")]
PATH = dict(PAGES)
NAV = [("news", "NEWS"), ("live", "LIVE"), ("disco", "DISCOGRAPHY"), ("profile", "PROFILE"), ("contact", "CONTACT")]

def url(lang, key):
    return ("en/" if lang == "en" else "") + PATH[key]

def rel(frm, to):
    depth = frm.count("/")
    r = "../" * depth + to
    return r if r else "./"

def L(lang, ja, en):
    return en if lang == "en" else ja

EXT = 'target="_blank" rel="noopener"'

# ---------- card builders ----------
def n_vis(n):
    md = n["date"][5:]; yr = n["date"][:4]
    return f'<div class="n-vis {n["cat"]}"><span class="tag {n["cat"]}">{n["cat"]}</span><div><div class="md">{md}</div><div class="yr">{yr}</div></div></div>'

def news_card(n, lang, group="news"):
    t = n[lang + "_t"]; b = n[lang + "_b"]
    more = L(lang, "公式発表を見る", "Read the official announcement")
    return f'''<li class="card n-card rv" data-group="{group}">
<div class="hit" role="button" tabindex="0" aria-haspopup="dialog">{n_vis(n)}<div class="n-txt"><h3>{e(t)}</h3></div></div>
<div class="detail"><div class="d-vis">{n_vis(n)}</div><div class="d-body"><span class="k">{n["cat"]} / {n["date"]}</span><h2>{e(t)}</h2><p>{e(b)}</p><a class="btn" href="{n["url"]}" {EXT}>{more} &#8599;</a></div></div>
</li>'''

def t_vis(lv, lang):
    wd = lv["wd_" + lang]
    return f'<div class="t-big"><div class="dd">{lv["d"]}</div><div class="mo">{lv["y"]}.{lv["m"]}<br>{wd}</div></div>'

MONTH = {"01": "JAN", "02": "FEB", "03": "MAR", "04": "APR", "05": "MAY", "06": "JUN", "07": "JUL", "08": "AUG", "09": "SEP", "10": "OCT", "11": "NOV", "12": "DEC"}

def ticket(lv, lang):
    t = lv[lang + "_t"]; v = lv[lang + "_v"]; b = lv[lang + "_b"]
    more = L(lang, "公演詳細・チケット", "Show details and tickets")
    lab = L(lang, ("日程", "会場"), ("Date", "Venue"))
    date_s = f'{lv["y"]}.{lv["m"]}.{lv["d"]} ({lv["wd_" + lang]})'
    return f'''<li class="card t-card rv" data-group="live">
<div class="hit" role="button" tabindex="0" aria-haspopup="dialog">
<div class="t-stub"><span class="mo">{MONTH[lv["m"]]}</span><span class="dd">{lv["d"]}</span><span class="wd">{lv["wd_en"]}</span></div>
<div class="t-body"><span class="yr">{lv["y"]}</span><h3>{e(t)}</h3><span class="vn">{e(v)}</span></div></div>
<div class="detail"><div class="d-vis">{t_vis(lv, lang)}</div><div class="d-body"><span class="k">LIVE</span><h2>{e(t)}</h2>
<dl><dt>{lab[0]}</dt><dd>{date_s}</dd><dt>{lab[1]}</dt><dd>{e(v)}</dd></dl><p>{e(b)}</p><a class="btn red" href="{lv["url"]}" {EXT}>{more} &#8599;</a></div></div>
</li>'''

def vclass(title):
    return "v%d" % (zlib.crc32(title.encode("utf-8")) % 6)

def sleeve(title, sub):
    return f'<div class="sleeve {vclass(title)}"><span class="disc" aria-hidden="true"></span><span class="sy">{e(sub)}</span><span class="st">{e(title)}</span></div>'

def sleeve_card(title, kind, date_disp, group, lang, body_html):
    sub = date_disp[:4] if date_disp[:4].isdigit() else "NEW"
    return f'''<li class="card s-card rv" data-group="{group}">
<div class="hit" role="button" tabindex="0" aria-haspopup="dialog">{sleeve(title, sub)}
<div class="s-meta"><span class="k">{e(kind)}</span><h3>{e(title)}</h3><span class="d">{e(date_disp)}</span></div></div>
<div class="detail"><div class="d-vis"><div class="sleeve-wrap">{sleeve(title, sub)}</div></div><div class="d-body">{body_html}</div></div>
</li>'''

def release_card(r, lang):
    dd = r[lang + "_date"]
    more = L(lang, "公式サイトで見る", "See it on the official site")
    body = f'<span class="k">{r["kind"]}</span><h2>{e(r["title"])}</h2><dl><dt>{L(lang,"種別","Format")}</dt><dd>{r["kind"]}</dd><dt>{L(lang,"リリース","Release")}</dt><dd>{e(dd)}</dd></dl><p>{e(r[lang + "_b"])}</p><a class="btn" href="{r["url"]}" {EXT}>{more} &#8599;</a>'
    return sleeve_card(r["title"], r["kind"], dd, "release", lang, body)

def disco_card(item, group, lang, src_url):
    title, date, kind, cats = item
    cat_html = "<br>".join(e(c) for c in cats) if cats else L(lang, "配信リリース", "Digital release")
    more = L(lang, "公式ディスコグラフィーで見る", "See the official discography")
    body = f'<span class="k">{kind}</span><h2>{e(title)}</h2><dl><dt>{L(lang,"種別","Format")}</dt><dd>{kind}</dd><dt>{L(lang,"発売日","Release")}</dt><dd>{date}</dd><dt>{L(lang,"品番","Catalog No.")}</dt><dd>{cat_html}</dd></dl><a class="btn" href="{src_url}" {EXT}>{more} &#8599;</a>'
    return sleeve_card(title, kind, date, group, lang, body)

def link_tiles(lang):
    out = []
    for i, (k, v, u) in enumerate(LINKS):
        out.append(f'<li><a class="l-tile{" fc" if i == 0 else ""} rv" href="{u}" {EXT}><span class="k">{k}</span><span class="v">{e(v)}</span></a></li>')
    return '<ul class="grid g4">' + "".join(out) + "</ul>"

def ph(label_b, label):
    return f'<div class="ph-l"><b>{label_b}</b>{label}</div>'

# ---------- page shell ----------
def shell(lang, key, title, desc, main, extra_head=""):
    p = url(lang, key)
    other = "ja" if lang == "en" else "en"
    p_other = url(other, key)
    r = lambda to: rel(p, to)
    css = r("assets/css/style.css") + "?v=" + VER
    js = r("assets/js/main.js") + "?v=" + VER
    navs = "".join(f'<a href="{r(url(lang, k))}"{" aria-current=\"page\"" if k == key else ""}>{lab}</a>' for k, lab in NAV)
    lang_sw = (f'<div class="lang" role="group" aria-label="Language">'
               f'<a href="{r(url("ja", key))}" hreflang="ja" lang="ja"{" aria-current=\"true\"" if lang == "ja" else ""}>JP</a>'
               f'<a href="{r(url("en", key))}" hreflang="en" lang="en"{" aria-current=\"true\"" if lang == "en" else ""}>EN</a></div>')
    credit_url = "https://silverfoxpro.com/" if lang == "en" else "https://silverfoxpro.com/jap/"
    strip = L(lang,
        '<b>PROPOSAL</b>　<span class="l">Silver Fox Production ATL, Inc. によるリニューアル提案サンプルです。公式サイトではありません。掲載情報は現行の nanase.jp より。</span><span class="s">リニューアル提案サンプル（公式サイトではありません）</span>',
        '<b>PROPOSAL</b>　<span class="l">A website renewal sample by Silver Fox Production ATL, Inc. This is not the official website. Information comes from the current nanase.jp.</span><span class="s">Renewal sample, not the official website</span>')
    ft_note = L(lang,
        '写真枠は正式素材に差し替え予定です。お問い合わせ・オンラインショップ・ファンクラブは現行の公式サービスへリンクしています。',
        'Photo frames will be replaced with official images. Contact, the online shop and the fan club link to the current official services.')
    fc = L(lang, "ファンクラブ", "FAN CLUB")
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="noindex,nofollow">
<link rel="canonical" href="{BASE}{p}">
<link rel="alternate" hreflang="ja" href="{BASE}{url("ja", key)}">
<link rel="alternate" hreflang="en" href="{BASE}{url("en", key)}">
<link rel="alternate" hreflang="x-default" href="{BASE}{url("ja", key)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{BASE}{p}">
<meta property="og:locale" content="{"en_US" if lang == "en" else "ja_JP"}">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="{r("assets/img/favicon.svg")}" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Noto+Sans+JP:wght@400;600;700&display=swap">
<link rel="stylesheet" href="{css}">
{extra_head}
</head>
<body>
<a class="skip" href="#main">{L(lang, "本文へ移動", "Skip to content")}</a>
<div class="proposal">{strip}</div>
<header class="hd"><div class="wrap">
<a class="logo" href="{r(url(lang, "top"))}" aria-label="AIKAWA NANASE {L(lang, "トップページ", "Home")}">AIKAWA <span>NANASE</span></a>
<button class="burger" type="button" aria-expanded="false" aria-controls="gnav" aria-label="{L(lang, "メニュー", "Menu")}"><span></span><span></span><span></span></button>
<nav class="nav" id="gnav" aria-label="{L(lang, "メインメニュー", "Main menu")}">{navs}{lang_sw}<a class="cta cta-m" href="http://dahlia-fc.com/" {EXT}>{fc} &#8599;</a></nav>
<a class="cta" href="http://dahlia-fc.com/" {EXT}>{fc} &#8599;</a>
</div></header>
<main id="main">
{main}
</main>
<footer class="ft"><div class="wrap">
<div class="ft-top"><a class="logo" href="{r(url(lang, "top"))}">AIKAWA <span>NANASE</span></a>
<nav class="ft-nav" aria-label="Footer">{navs.replace(' aria-current="page"', '')}<a href="http://shop.nanase.jp/" {EXT}>ONLINE SHOP</a><a href="http://dahlia-fc.com/" {EXT}>FAN CLUB</a></nav></div>
<div class="ft-bottom"><div class="note">{ft_note}<br>COPYRIGHT &copy;2011 THE SEVEN SEAS. ALL RIGHTS RESERVED.</div>
<p class="credit">Website designed by <a href="{credit_url}" {EXT}><strong>Silver Fox Production ATL, Inc.</strong></a></p></div>
</div></footer>
<script src="{js}" defer></script>
</body>
</html>'''

def sec(id_, h2, small, inner, more=None):
    m = f'<a class="more" href="{more[0]}">{more[1]}</a>' if more else ""
    return f'<section class="sec" id="{id_}" aria-labelledby="{id_}-h"><div class="wrap"><div class="sec-hd"><h2 id="{id_}-h"><small>{small}</small>{h2}</h2>{m}</div>{inner}</div></section>'

def ptitle(h1, sub, extra=""):
    return f'<div class="ptitle"><div class="wrap"><h1>{h1}</h1><p>{sub}</p>{extra}</div></div>'

# ---------- pages ----------
def top(lang):
    p = url(lang, "top"); r = lambda k: rel(p, url(lang, k))
    lead = L(lang,
        "1995年のデビューから30年。ROCK KINGDOM TOUR 2026 を日本武道館で締めくくり、2027年は Billboard Live Tour 〜MOON DANCE〜 と Rock'N'Roll Journey へ。",
        "Thirty years after her 1995 debut, ROCK KINGDOM TOUR 2026 closed at Nippon Budokan. In 2027 the journey continues with Billboard Live Tour 〜MOON DANCE〜 and Rock'N'Roll Journey.")
    nl = LIVES[0]
    feat = (f'<dl class="hero-feature"><dt>NEXT LIVE</dt><dd>{nl["y"]}.{nl["m"]}.{nl["d"]}　{e(nl[lang + "_t"])}</dd>'
            f'<dt>NEW</dt><dd>Challengers. {L(lang, "配信中", "out now")}</dd>'
            f'<dt>BEST</dt><dd>{L(lang, "30周年ベストアルバム 発売決定", "30th anniversary best album announced")}</dd></dl>')
    hero = f'''<section class="hero" aria-label="{L(lang, "メインビジュアル", "Main visual")}"><div class="wrap"><div class="hero-grid">
<div class="hero-copy"><div><p class="kicker">30th ANNIVERSARY / SINCE 1995</p>
<h1>AIKAWA<span class="r">NANASE</span><span class="sr">{L(lang, " 相川七瀬 オフィシャルサイト", " Official Website")}</span></h1></div>
<p class="lead">{e(lead)}</p>
<div class="hero-actions"><a class="btn red" href="{r("live")}">{L(lang, "ライブ日程", "LIVE SCHEDULE")}</a><a class="btn" href="{r("news")}">{L(lang, "最新情報", "LATEST NEWS")}</a></div>
{feat}</div>
<div class="ph hero-photo" role="img" aria-label="{L(lang, "メインビジュアル（写真差し替え予定）", "Main visual (photo to be supplied)")}"><span class="moon" aria-hidden="true"></span>{ph("PHOTO", L(lang, "メインビジュアル差し替え予定／推奨 16:9 横", "Main visual to be supplied / 16:9 landscape"))}</div>
</div></div></section>'''
    news = sec("news", "NEWS", L(lang, "最新情報", "LATEST"), '<ul class="grid g4">' + "".join(news_card(n, lang) for n in NEWS[:4]) + "</ul>", (r("news"), L(lang, "すべて見る", "VIEW ALL")))
    live = sec("live", "LIVE", L(lang, "ライブ・イベント", "SHOWS AND EVENTS"), '<ul class="grid g3">' + "".join(ticket(lv, lang) for lv in LIVES) + "</ul>", (r("live"), L(lang, "スケジュール", "SCHEDULE")))
    rel_ = sec("release", "RELEASE", L(lang, "リリース", "NEW MUSIC"), '<ul class="grid g4">' + "".join(release_card(x, lang) for x in RELEASES) + "</ul>", (r("disco"), "DISCOGRAPHY"))
    video = sec("video", "VIDEO", L(lang, "映像", "WATCH"),
        f'<div class="video rv"><button type="button" data-yt="zUi1gnsFEJs" aria-label="{L(lang, "YouTubeで動画を再生", "Play the video on YouTube")}"><span class="play" aria-hidden="true"></span><span class="vl">{L(lang, "クリックで再生（YouTube）", "CLICK TO PLAY / YOUTUBE")}</span></button></div>',
        ("https://www.youtube.com/channel/UCDmW7aoLTqCTMrNHzvOpC4Q\" target=\"_blank\" rel=\"noopener", "YOUTUBE"))
    links = sec("links", "LINKS", L(lang, "公式リンク", "OFFICIAL LINKS"), link_tiles(lang))
    band = f'''<section class="sec" aria-label="Fan club"><div class="wrap"><div class="cta-band"><p>SEE YOU AT THE <span>LIVE</span></p>
<div class="hero-actions"><a class="btn red" href="http://dahlia-fc.com/" {EXT}>{L(lang, "ファンクラブ Dahlia", "FAN CLUB Dahlia")} &#8599;</a><a class="btn" href="{r("contact")}">{L(lang, "お問い合わせ", "CONTACT")}</a></div></div></div></section>'''
    ld = {"@context": "https://schema.org", "@type": "Person", "name": "相川七瀬", "alternateName": "AIKAWA NANASE",
          "birthDate": "1975-02-16", "birthPlace": "Osaka, Japan", "jobTitle": "Singer", "url": "https://www.nanase.jp/",
          "sameAs": [u for _, _, u in LINKS[2:7]]}
    head = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>"
    title = L(lang, "相川七瀬 AIKAWA NANASE OFFICIAL WEBSITE", "AIKAWA NANASE Official Website")
    desc = L(lang, "相川七瀬オフィシャルサイト。最新ニュース、ライブ・イベント情報、ディスコグラフィー、プロフィール。",
             "The official website of AIKAWA NANASE. News, live shows and events, discography and profile.")
    return shell(lang, "top", title, desc, hero + news + live + rel_ + video + links + band, head)

def news_page(lang):
    main = ptitle("NEWS<span>.</span>", L(lang, "最新情報・メディア出演・ライブのお知らせ", "Announcements, media appearances and live news"))
    main += sec("all", "INFORMATION", L(lang, "お知らせ一覧", "ALL NEWS"), '<ul class="grid g4">' + "".join(news_card(n, lang) for n in NEWS) + "</ul>",
                (ORIG + "/information/\" target=\"_blank\" rel=\"noopener", L(lang, "過去のお知らせ", "ARCHIVE")))
    return shell(lang, "news", L(lang, "NEWS｜相川七瀬 AIKAWA NANASE", "NEWS | AIKAWA NANASE"),
                 L(lang, "相川七瀬の最新ニュース、メディア出演、ライブ情報。", "The latest news, media appearances and live announcements from AIKAWA NANASE."), main)

def live_page(lang):
    main = ptitle("LIVE<span>.</span>", L(lang, "ライブ・イベントスケジュール", "Live and event schedule"),
                  f'<div class="subnav"><a href="#upcoming">UPCOMING</a><a href="#y2026">2026</a></div>')
    main += sec("upcoming", "UPCOMING", L(lang, "これからの公演", "NEXT SHOWS"), '<ul class="grid g3">' + "".join(ticket(lv, lang) for lv in LIVES) + "</ul>")
    acts = "".join(f'<li><span class="dt">{d}</span><span>{e(ja if lang == "ja" else en)}</span></li>' for d, ja, en in ACT2026)
    main += sec("y2026", "2026", L(lang, "2026年の活動", "2026 ACTIVITY"), f'<ul class="act rv">{acts}</ul>',
                (ORIG + "/biographytop/\" target=\"_blank\" rel=\"noopener", L(lang, "過去の活動", "PAST YEARS")))
    return shell(lang, "live", L(lang, "LIVE｜相川七瀬 AIKAWA NANASE", "LIVE | AIKAWA NANASE"),
                 L(lang, "相川七瀬のライブ・イベントスケジュール。Billboard Live Tour 2027、Rock'N'Roll Journey 2027 ほか。",
                   "Live and event schedule for AIKAWA NANASE, including Billboard Live Tour 2027 and Rock'N'Roll Journey 2027."), main)

def disco_page(lang):
    main = ptitle("DISCO<span>GRAPHY</span>", L(lang, "シングル・アルバム一覧", "Singles and albums"),
                  '<div class="subnav"><a href="#albums">ALBUMS</a><a href="#singles">SINGLES</a></div>')
    main += sec("albums", "ALBUMS", L(lang, "アルバム", "ALBUMS"), '<ul class="grid g6">' + "".join(disco_card(a, "albums", lang, ORIG + "/discography-album/") for a in ALBUMS) + "</ul>")
    main += sec("singles", "SINGLES", L(lang, "シングル", "SINGLES"), '<ul class="grid g6">' + "".join(disco_card(s, "singles", lang, ORIG + "/discography-single/") for s in SINGLES) + "</ul>",
                (ORIG + "/discography-dvd/\" target=\"_blank\" rel=\"noopener", "DVD"))
    return shell(lang, "disco", L(lang, "DISCOGRAPHY｜相川七瀬 AIKAWA NANASE", "DISCOGRAPHY | AIKAWA NANASE"),
                 L(lang, "相川七瀬のディスコグラフィー。デビューシングル「夢見る少女じゃいられない」から最新作まで。",
                   "The AIKAWA NANASE discography, from her debut single to her latest releases."), main)

def profile_page(lang):
    rows = L(lang,
        [("NAME", "相川七瀬（あいかわ ななせ）"), ("BORN", "1975年2月16日"), ("FROM", "大阪府"), ("BLOOD", "AB型"), ("DEBUT", "1995年11月8日「夢見る少女じゃいられない」")],
        [("NAME", "AIKAWA NANASE（相川七瀬）"), ("BORN", "February 16, 1975"), ("FROM", "Osaka, Japan"), ("BLOOD", "Type AB"), ("DEBUT", "November 8, 1995, “Yumemiru Shoujo ja Irarenai”")])
    dl = "".join(f"<dt>{k}</dt><dd>{e(v)}</dd>" for k, v in rows)
    intro = L(lang, "1995年、織田哲郎プロデュースのシングル「夢見る少女じゃいられない」でデビュー。2025年にデビュー30周年を迎え、全国ツアーの最終公演を日本武道館で行った。音楽活動に加え、小説などの執筆も手がける。",
              "She debuted in 1995 with the single “Yumemiru Shoujo ja Irarenai,” produced by Tetsuro Oda. She marked 30 years since her debut in 2025 and closed her national tour at Nippon Budokan. Alongside music, she has also written novels and other books.")
    rel_links = "".join(f'<li><a href="{u}" {EXT}>{e(n)} &#8599;</a></li>' for n, u in RELATED)
    prof = f'''<section class="sec" aria-label="Profile"><div class="wrap"><div class="prof">
<div class="ph" role="img" aria-label="{L(lang, "プロフィール写真（差し替え予定）", "Profile photo (to be supplied)")}"><span class="moon" aria-hidden="true"></span>{ph("PHOTO", L(lang, "プロフィール写真差し替え予定／推奨 4:5", "Profile photo to be supplied / 4:5"))}</div>
<div><p class="intro">{e(intro)}</p><dl>{dl}</dl><ul class="rel">{rel_links}</ul></div></div></div></section>'''
    tl = "".join(f'<li><span class="y">{y.replace(chr(0x2013), " to " if lang == "en" else "〜")}</span><p>{e(ja if lang == "ja" else en)}</p></li>' for y, ja, en in CAREER)
    main = ptitle("PRO<span>FILE</span>", L(lang, "相川七瀬 プロフィール", "About AIKAWA NANASE")) + prof
    main += sec("career", "CAREER", L(lang, "これまでの歩み", "HIGHLIGHTS"), f'<ol class="tl rv">{tl}</ol>',
                (ORIG + "/biographytop/\" target=\"_blank\" rel=\"noopener", "BIOGRAPHY"))
    return shell(lang, "profile", L(lang, "PROFILE｜相川七瀬 AIKAWA NANASE", "PROFILE | AIKAWA NANASE"),
                 L(lang, "相川七瀬のプロフィールとこれまでの歩み。1975年大阪生まれ、1995年デビュー。",
                   "Profile and career highlights of AIKAWA NANASE, born in Osaka in 1975 and debuting in 1995."), main)

def contact_page(lang):
    box = f'''<section class="sec" aria-label="Contact"><div class="wrap"><div class="contact-box">
<div><h2>{L(lang, "お問い合わせ", "Get in touch")}</h2>
<p>{L(lang, "お仕事のご依頼やお問い合わせは、オフィシャルサイトのお問い合わせフォームで受け付けています。", "For business inquiries and other questions, please use the contact form on the official website.")}</p>
<p class="notice">{L(lang, "このサンプルサイトにはフォームの送信機能を接続していません。下のボタンから現行の公式フォームへ移動します。", "Form sending is not connected on this sample site. The button below opens the current official form.")}</p>
<a class="btn red" href="{ORIG}/contact/" {EXT}>{L(lang, "お問い合わせフォームへ", "Open the contact form")} &#8599;</a></div>
<div class="contact-side">
<a class="l-tile fc" href="http://dahlia-fc.com/" {EXT}><span class="k">OFFICIAL FAN CLUB</span><span class="v">Dahlia</span></a>
<a class="l-tile" href="http://shop.nanase.jp/" {EXT}><span class="k">ONLINE SHOP</span><span class="v">NANASE SHOP</span></a>
</div></div></div></section>'''
    main = ptitle("CONTACT<span>.</span>", L(lang, "お問い合わせ", "Contact")) + box
    main += sec("links", "LINKS", L(lang, "公式リンク", "OFFICIAL LINKS"), link_tiles(lang))
    return shell(lang, "contact", L(lang, "CONTACT｜相川七瀬 AIKAWA NANASE", "CONTACT | AIKAWA NANASE"),
                 L(lang, "相川七瀬オフィシャルサイトへのお問い合わせ。", "Contact the official website of AIKAWA NANASE."), main)

BUILDERS = {"top": top, "news": news_page, "live": live_page, "disco": disco_page, "profile": profile_page, "contact": contact_page}

# ---------- write ----------
if os.path.exists(OUT):
    for n in os.listdir(OUT):
        if n in (".git", "src", "README.md", ".gitignore"): continue
        pth = os.path.join(OUT, n)
        shutil.rmtree(pth) if os.path.isdir(pth) else os.remove(pth)
os.makedirs(OUT + "/assets/css"); os.makedirs(OUT + "/assets/js"); os.makedirs(OUT + "/assets/img")
css = open(SRC + "/style.css", encoding="utf-8").read(); js = open(SRC + "/main.js", encoding="utf-8").read()
VER = hashlib.sha1((css + js).encode()).hexdigest()[:10]
open(OUT + "/assets/css/style.css", "w", encoding="utf-8").write(css)
open(OUT + "/assets/js/main.js", "w", encoding="utf-8").write(js)
open(OUT + "/assets/img/favicon.svg", "w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#1d1d1f"/><text x="32" y="45" font-family="Helvetica,Arial,sans-serif" font-weight="700" font-size="34" text-anchor="middle" fill="#fff">N</text></svg>')
for lang in ("ja", "en"):
    for key, _ in PAGES:
        p = url(lang, key)
        os.makedirs(os.path.join(OUT, p), exist_ok=True)
        open(os.path.join(OUT, p, "index.html"), "w", encoding="utf-8").write(BUILDERS[key](lang))
# 404
nf = open(os.path.join(OUT, "index.html"), encoding="utf-8").read()
open(os.path.join(OUT, "404.html"), "w", encoding="utf-8").write(
    '<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>404 | AIKAWA NANASE</title>'
    '<style>body{margin:0;background:#fff;color:#1d1d1f;font-family:system-ui,sans-serif;display:grid;place-items:center;min-height:100vh;text-align:center}a{color:#0066cc}</style></head>'
    '<body><div><p style="font-size:64px;margin:0">404</p><p>ページが見つかりません / Page not found</p><p><a href="/nanase/">TOP</a> ・ <a href="/nanase/en/">EN</a></p></div></body></html>')
open(OUT + "/robots.txt", "w").write("# Proposal site: keep out of search results\nUser-agent: *\nDisallow: /\n")
open(OUT + "/.nojekyll", "w").write("")
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
for lang in ("ja", "en"):
    for key, _ in PAGES:
        sm.append(f'<url><loc>{BASE}{url(lang, key)}</loc><xhtml:link rel="alternate" hreflang="ja" href="{BASE}{url("ja", key)}"/><xhtml:link rel="alternate" hreflang="en" href="{BASE}{url("en", key)}"/></url>')
sm.append("</urlset>")
open(OUT + "/sitemap.xml", "w").write("\n".join(sm))
print("built", VER)
