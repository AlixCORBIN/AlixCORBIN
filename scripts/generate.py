"""Génère les SVG dynamiques du README (écran d'accueil, tableau d'affichage, barre du menu).

Lancé chaque jour par .github/workflows/refresh.yml.
Variables : GITHUB_TOKEN (facultatif, pour l API), GH_USER (défaut : AlixCORBIN).
Sans token, `--demo` produit des données factices pour prévisualiser.
"""
import base64
import json
import os
import re
import random
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

USER = os.environ.get( "GH_USER", "AlixCORBIN" )
OUT = Path( __file__ ).resolve().parent.parent / "assets"
FONT = "Nunito, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
TZ = ZoneInfo( "Europe/Paris" )

JOURS = [ "lun.", "mar.", "mer.", "jeu.", "ven.", "sam.", "dim." ]
MOIS = [ "janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc." ]

UA = { "User-Agent": "Mozilla/5.0 (profil AlixCORBIN)" }


def get( url, api=False ):
	headers = dict( UA )
	token = os.environ.get( "GITHUB_TOKEN" )
	if api and token:
		headers["Authorization"] = f"Bearer {token}"
	with urllib.request.urlopen( urllib.request.Request( url, headers=headers ), timeout=30 ) as r:
		return r.read().decode( "utf-8" )


def fetch():
	"""Même source que le graphe affiché sous le README : la page publique des contributions."""
	html = get( f"https://github.com/users/{USER}/contributions" )
	tips = {}
	for m in re.finditer( r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)</tool-tip>', html ):
		n = re.match( r"\s*([\d,]+) contribution", m.group( 2 ) )
		tips[m.group( 1 )] = int( n.group( 1 ).replace( ",", "" ) ) if n else 0
	days = []
	for m in re.finditer( r'<td[^>]*>', html ):
		td = m.group( 0 )
		d, i, lv = ( re.search( rf'{k}="([^"]+)"', td ) for k in ( "data-date", "id", "data-level" ) )
		if d and i and lv:
			days.append( ( date.fromisoformat( d.group( 1 ) ), tips.get( i.group( 1 ), 0 ), int( lv.group( 1 ) ) ) )
	if not days:
		raise SystemExit( "Calendrier des contributions introuvable" )
	days.sort()

	repos = [ r for r in json.loads( get( f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner", api=True ) ) if not r["fork"] ]
	langs = {}
	for r in repos:
		for name, size in json.loads( get( r["languages_url"], api=True ) ).items():
			prev = langs.get( name, ( 0, LANG_COLORS.get( name, "#9aa5ae" ) ) )
			langs[name] = ( prev[0] + size, prev[1] )
	return {
		"days": days,
		"total": sum( c for _, c, _ in days ),
		"repos": len( repos ),
		"stars": sum( r["stargazers_count"] for r in repos ),
		"langs": langs,
	}


LANG_COLORS = {
	"JavaScript": "#f1e05a", "TypeScript": "#3178c6", "Python": "#3572A5", "HTML": "#e34c26", "CSS": "#663399",
	"PHP": "#4F5D95", "Java": "#b07219", "C": "#555555", "C++": "#f34b7d", "C#": "#178600", "Shell": "#89e051",
	"PowerShell": "#012456", "Kotlin": "#A97BFF", "Dart": "#00B4AB", "Vue": "#41b883", "TeX": "#3D6117",
	"SCSS": "#c6538c", "Go": "#00ADD8", "Rust": "#dea584", "Dockerfile": "#384d54", "Batchfile": "#C1F12E",
}


def demo():
	today = datetime.now( TZ ).date()
	start = today - timedelta( days=364 + ( today.weekday() + 1 ) % 7 )
	rnd = random.Random( 4 )
	days = []
	for i in range( ( today - start ).days + 1 ):
		c = rnd.choice( [ 0, 0, 1, 2, 3, 5, 8, 12 ] )
		days.append( ( start + timedelta( i ), c, min( 4, ( c + 2 ) // 3 ) ) )
	return {
		"days": days, "total": sum( c for _, c, _ in days ), "repos": 14, "stars": 9,
		"langs": { "JavaScript": ( 900, "#f1e05a" ), "Python": ( 400, "#3572A5" ), "HTML": ( 300, "#e34c26" ),
			"CSS": ( 200, "#663399" ), "C++": ( 80, "#f34b7d" ), "Java": ( 60, "#b07219" ) },
	}


def streaks( days ):
	today = datetime.now( TZ ).date()
	counts = { d: c for d, c, _ in days }
	cur = 0
	d = today if counts.get( today, 0 ) else today - timedelta( 1 )
	while counts.get( d, 0 ) > 0:
		cur += 1
		d -= timedelta( 1 )
	best = run = 0
	for _, c, _ in sorted( days ):
		run = run + 1 if c else 0
		best = max( best, run )
	return cur, best


def esc( s ):
	return s.replace( "&", "&amp;" ).replace( "<", "&lt;" ).replace( ">", "&gt;" )


# ---------------------------------------------------------------- écran d'accueil

def intro_svg():
	W, H = 860, 300
	return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Attention, santé et sécurité. Bonjour, je suis Alix Corbin, apprenti développeur.">
<style>
.t{{font-family:{FONT}}}
.blink{{animation:bl 2.4s ease-in-out infinite}}
@keyframes bl{{0%,100%{{opacity:.25}}50%{{opacity:1}}}}
.in{{animation:fi 1.6s ease-out both}}
.in2{{animation:fi 1.6s .5s ease-out both}}
@keyframes fi{{from{{opacity:0}}to{{opacity:1}}}}
@media (prefers-reduced-motion:reduce){{.blink,.in,.in2{{animation:none;opacity:1}}}}
</style>
<rect width="{W}" height="{H}" rx="18" fill="#000"/>
<g class="in">
<g transform="translate({W/2 - 278} 34)">
<path d="M22 2 L42 38 L2 38 Z" fill="#fdd835" stroke="#fdd835" stroke-width="3" stroke-linejoin="round"/>
<text x="22" y="34" text-anchor="middle" class="t" font-size="24" font-weight="900" fill="#000">!</text>
</g>
<text x="{W/2 + 26}" y="66" text-anchor="middle" class="t" font-size="26" font-weight="800" fill="#fff" letter-spacing="1">ATTENTION - SANTÉ ET SÉCURITÉ</text>
<line x1="70" y1="88" x2="{W-70}" y2="88" stroke="#fff" stroke-opacity=".35" stroke-width="1.5"/>
</g>
<g class="in2 t" fill="#fff" font-size="19" font-weight="700" text-anchor="middle">
<text x="{W/2}" y="132">BONJOUR, JE SUIS <tspan fill="#4ac0e0">ALIX CORBIN</tspan>, APPRENTI DÉVELOPPEUR.</text>
<text x="{W/2}" y="164" font-size="16" fill="#d8dee4">DÉVELOPPEUR D'APPLICATIONS INDUSTRIELLES · IHM &amp; SYSTÈMES TEMPS RÉEL</text>
<text x="{W/2}" y="192" font-size="16" fill="#d8dee4">ALTERNANT CHEZ <tspan fill="#4ac0e0">FAURE HERMAN</tspan> · BUT INFORMATIQUE, IUT DE LAVAL</text>
<text x="{W/2}" y="220" font-size="14" fill="#8c96a0">CE PROFIL REPREND LE MENU DE MON PORTFOLIO. CHOISISSEZ UNE CHAÎNE CI-DESSOUS.</text>
</g>
<g class="blink t" font-size="20" font-weight="800" fill="#fff" text-anchor="middle">
<text x="{W/2 - 22}" y="268" text-anchor="end">Appuyez sur</text>
<circle cx="{W/2 - 2}" cy="261" r="14" fill="#fff"/>
<text x="{W/2 - 2}" y="268" fill="#000" font-size="18">A</text>
<text x="{W/2 + 18}" y="268" text-anchor="start">pour continuer.</text>
</g>
</svg>
'''


# ---------------------------------------------------------------- tableau d'affichage

def board_svg( data ):
	W, H = 860, 350
	cur, best = streaks( data["days"] )
	days = sorted( data["days"] )[-53 * 7:]
	colors = [ "#e9eef2", "#6fcdec", "#33b3e0", "#0d8fcc", "#005f9e" ]

	cell, gap = 11, 3
	gx, gy = 52, 126
	first = days[0][0]
	offset = ( first.weekday() + 1 ) % 7         # semaine commençant le dimanche, comme GitHub
	cells, months, last_month = [], [], None
	for i, ( d, c, lv ) in enumerate( days ):
		k = i + offset
		col, row = k // 7, k % 7
		x, y = gx + col * ( cell + gap ), gy + row * ( cell + gap )
		cells.append( f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{colors[lv]}"><title>{d.isoformat()} : {c}</title></rect>' )
		if d.day <= 7 and d.month != last_month and row == 0:
			months.append( f'<text x="{x}" y="{gy-8}" class="s">{MOIS[d.month-1]}</text>' )
			last_month = d.month
	for r, lbl in ( ( 1, "lun." ), ( 3, "mer." ), ( 5, "ven." ) ):
		months.append( f'<text x="{gx-8}" y="{gy + r*(cell+gap) + 9}" class="s" text-anchor="end">{lbl}</text>' )

	total_lang = sum( s for s, _ in data["langs"].values() ) or 1
	top = sorted( data["langs"].items(), key=lambda kv: -kv[1][0] )[:6]
	bar, bx, bw = [], 52, W - 104
	for name, ( size, color ) in top:
		w = bw * size / total_lang
		bar.append( f'<rect x="{bx:.1f}" y="248" width="{max( w, 1 ):.1f}" height="10" fill="{color}"/>' )
		bx += w
	legend = []
	for i, ( name, ( size, color ) ) in enumerate( top ):
		lx = 52 + ( i % 6 ) * 126
		legend.append( f'<circle cx="{lx+5}" cy="279" r="5" fill="{color}"/><text x="{lx+15}" y="283" class="s" font-size="12.5">{esc( name )} {100*size/total_lang:.0f}%</text>' )

	stats = [ ( "Contributions (1 an)", data["total"] ), ( "Série actuelle", f"{cur} j" ), ( "Meilleure série", f"{best} j" ),
		( "Dépôts publics", data["repos"] ), ( "Étoiles", data["stars"] ) ]
	tiles = []
	sw = ( W - 104 - 4 * 12 ) / 5
	for i, ( lbl, val ) in enumerate( stats ):
		sx = 52 + i * ( sw + 12 )
		tiles.append( f'<rect x="{sx:.1f}" y="40" width="{sw:.1f}" height="50" rx="16" fill="#fff" stroke="#c9d3da"/>'
			f'<text x="{sx + sw/2:.1f}" y="64" class="v" text-anchor="middle">{val}</text><text x="{sx + sw/2:.1f}" y="81" class="s" text-anchor="middle">{lbl}</text>' )

	now = datetime.now( TZ )
	return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Tableau d'affichage : {data["total"]} contributions sur un an, série actuelle {cur} jours.">
<style>
text{{font-family:{FONT}}}
.s{{font-size:11.5px;fill:#6b7a88;font-weight:700}}
.v{{font-size:19px;fill:#0091d5;font-weight:900}}
.h{{font-size:17px;fill:#2c3e50;font-weight:900}}
</style>
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#eef1f3"/></linearGradient>
<pattern id="lines" width="6" height="6" patternUnits="userSpaceOnUse"><rect width="6" height="6" fill="none"/><line x1="0" y1="5.5" x2="6" y2="5.5" stroke="#dfe4e8" stroke-width="1"/></pattern>
</defs>
<rect x="2" y="2" width="{W-4}" height="{H-4}" rx="22" fill="url(#bg)" stroke="#b9bec3" stroke-width="2.5"/>
<rect x="8" y="8" width="{W-16}" height="{H-16}" rx="18" fill="url(#lines)" opacity=".5"/>
<text x="52" y="28" class="h">Tableau d'affichage</text>
<text x="{W-52}" y="28" class="s" text-anchor="end">mis à jour le {JOURS[now.weekday()]} {now.day}/{now.month}</text>
{"".join( tiles )}
{"".join( months )}
{"".join( cells )}
<text x="52" y="238" class="s">Langages les plus utilisés</text>
<clipPath id="cb"><rect x="52" y="248" width="{W-104}" height="10" rx="5"/></clipPath>
<g clip-path="url(#cb)">{"".join( bar )}</g>
{"".join( legend )}
<text x="{W/2}" y="322" class="s" text-anchor="middle" font-size="11">Mis à jour chaque nuit depuis mon graphe de contributions GitHub</text>
</svg>
'''


# ---------------------------------------------------------------- barre du menu

def menubar_svg():
	W, H = 860, 150
	now = datetime.now( TZ )
	when = f"{JOURS[now.weekday()]} {now.day} {MOIS[now.month-1]}"
	return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Barre du menu : {when}">
<style>
text{{font-family:{FONT}}}
.pulse{{animation:p 3s ease-in-out infinite}}
@keyframes p{{0%,100%{{opacity:.55}}50%{{opacity:1}}}}
@media (prefers-reduced-motion:reduce){{.pulse{{animation:none}}}}
</style>
<defs>
<linearGradient id="bar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f4f5f6"/><stop offset="1" stop-color="#d9dcdf"/></linearGradient>
<radialGradient id="btn" cx=".5" cy=".35" r=".7"><stop offset="0" stop-color="#ffffff"/><stop offset=".8" stop-color="#e9ecef"/><stop offset="1" stop-color="#cfd4d8"/></radialGradient>
<filter id="sh" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="0" dy="2" stdDeviation="2.5" flood-color="#000" flood-opacity=".22"/></filter>
</defs>
<path d="M0 46 H190 Q230 46 250 22 Q262 8 290 8 H570 Q598 8 610 22 Q630 46 670 46 H{W} V{H} H0 Z" fill="url(#bar)" stroke="#aab1b7" stroke-width="2"/>
<path d="M0 52 H186 Q226 52 248 28 Q262 14 290 14 H570 Q598 14 612 28 Q634 52 674 52 H{W}" fill="none" stroke="#4ac0e0" stroke-width="2.5" class="pulse"/>
<text x="{W/2}" y="74" text-anchor="middle" font-size="40" font-weight="800" fill="#8a949c" letter-spacing="1">{when}</text>
<text x="{W/2}" y="106" text-anchor="middle" font-size="15" font-weight="800" fill="#9aa3aa">Portfolio Alix CORBIN</text>
<g filter="url(#sh)"><circle cx="100" cy="102" r="38" fill="url(#btn)" stroke="#b4bbc1" stroke-width="2.5"/></g>
<circle cx="100" cy="102" r="31" fill="none" stroke="#4ac0e0" stroke-width="2" class="pulse"/>
<text x="100" y="109" text-anchor="middle" font-size="20" font-weight="900" fill="#7c868e">Alix</text>
<g filter="url(#sh)"><circle cx="{W-100}" cy="102" r="38" fill="url(#btn)" stroke="#b4bbc1" stroke-width="2.5"/></g>
<circle cx="{W-100}" cy="102" r="31" fill="none" stroke="#4ac0e0" stroke-width="2" class="pulse"/>
<rect x="{W-118}" y="90" width="36" height="25" rx="3" fill="#fff" stroke="#7c868e" stroke-width="2.5"/>
<path d="M{W-118} 92 L{W-100} 105 L{W-82} 92" fill="none" stroke="#7c868e" stroke-width="2.5" stroke-linejoin="round"/>
</svg>
'''


# ---------------------------------------------------------------- carte complète (fond blanc)

TILES = [ "profil", "but", "alternance", "ihm", "casino", "trackmerdia", "mii", "arduino", "stats", "stage", "groupes", "culture" ]
SKILLS = "https://skillicons.dev/icons?i=js,nodejs,python,java,html,css,threejs,supabase,mysql,arduino,linux,git&perline=12"


def uri( svg_text ):
	return "data:image/svg+xml;base64," + base64.b64encode( svg_text.encode( "utf-8" ) ).decode()


def skills_svg():
	try:
		with urllib.request.urlopen( urllib.request.Request( SKILLS, headers={ "User-Agent": "Mozilla/5.0" } ), timeout=20 ) as r:
			return r.read().decode( "utf-8" )
	except Exception as e:
		print( "skillicons indisponible :", e, file=sys.stderr )
		cached = OUT / "skills.svg"
		return cached.read_text( encoding="utf-8" ) if cached.exists() else None


def profile_svg( board, menubar, skills ):
	W = 900
	parts, y = [], 20
	for i, name in enumerate( TILES ):
		t = ( OUT / "tiles" / f"{name}.svg" ).read_text( encoding="utf-8" )
		parts.append( f'<image href="{uri( t )}" x="{50 + ( i % 4 ) * 200}" y="{y + ( i // 4 ) * 116}" width="200" height="116"/>' )
	y += 3 * 116 + 20
	about = ( OUT / "about.svg" ).read_text( encoding="utf-8" )
	parts.append( f'<image href="{uri( about )}" x="20" y="{y}" width="860" height="300"/>' )
	y += 300 + 20
	if skills:
		parts.append( f'<image href="{uri( skills )}" x="{( W - 666.75 ) / 2}" y="{y}" width="666.75" height="48"/>' )
		y += 48 + 20
	parts.append( f'<image href="{uri( board )}" x="20" y="{y}" width="860" height="350"/>' )
	y += 350 + 20
	parts.append( f'<image href="{uri( menubar )}" x="20" y="{y}" width="860" height="150"/>' )
	H = y + 150 + 20
	return ( f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
		f'aria-label="Profil d\'Alix Corbin façon menu de console : chaînes du portfolio, à propos, contributions GitHub.">'
		f'<rect width="{W}" height="{H}" rx="24" fill="#ffffff"/>' + "".join( parts ) + "</svg>\n" )


def main():
	data = demo() if "--demo" in sys.argv else fetch()
	OUT.mkdir( parents=True, exist_ok=True )
	board, menubar, skills = board_svg( data ), menubar_svg(), skills_svg()
	( OUT / "board.svg" ).write_text( board, encoding="utf-8" )
	( OUT / "menubar.svg" ).write_text( menubar, encoding="utf-8" )
	if skills:
		( OUT / "skills.svg" ).write_text( skills, encoding="utf-8" )
	( OUT / "profile.svg" ).write_text( profile_svg( board, menubar, skills ), encoding="utf-8" )


if __name__ == "__main__":
	main()
