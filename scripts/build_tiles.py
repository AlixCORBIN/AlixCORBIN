"""Génère les tuiles de chaînes (assets/tiles/*.svg) à partir des visuels du portfolio.

Usage : python scripts/build_tiles.py <dossier du repo AlixCORBIN.github.io>
Les images sont intégrées en base64 (une image <img> sur GitHub ne charge rien d'externe).
"""
import base64
import io
import sys
from pathlib import Path

from PIL import Image

W, H = 200, 116          # taille d'une tuile, marge comprise
M = 5                    # marge autour de la tuile
FONT = "Nunito, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"

# (fichier, titre, image ou None, dessin de repli)
CHANNELS = [
	( "profil",     "Profil Pro",      None,                          "profil" ),
	( "but",        "BUT Info",        "assets/but_bg.webp",          None ),
	( "alternance", "Alternance",      "assets/alternance_bg.webp",   None ),
	( "ihm",        "Projets IHM",     "assets/IHMHome.png",          None ),
	( "casino",     "Casino",          "assets/casino_bg.webp",       None ),
	( "trackmerdia","TrackMerdia",     "jeux/tiles/racing.webp",      None ),
	( "mii",        "Mii",             None,                          "mii" ),
	( "arduino",    "Arduino",         "assets/arduino_bg.webp",      None ),
	( "stats",      "Statistiques",    "assets/stats_bg.webp",        None ),
	( "stage",      "Stage",           "assets/stage_bg.webp",        None ),
	( "groupes",    "Groupe Générator", None,                         "groupes" ),
	( "culture",    "Culture",         "assets/culture_bg.webp",      None ),
]


def tile_path( x, y, w, h, bulge=5, r=14 ):
	"""Rectangle arrondi aux flancs légèrement bombés, comme les chaînes du menu."""
	x2, y2 = x + w, y + h
	return (
		f"M{x+r},{y} H{x2-r} Q{x2},{y} {x2},{y+r} "
		f"Q{x2+bulge},{y+h/2} {x2},{y2-r} "
		f"Q{x2},{y2} {x2-r},{y2} H{x+r} Q{x},{y2} {x},{y2-r} "
		f"Q{x-bulge},{y+h/2} {x},{y+r} Q{x},{y} {x+r},{y} Z"
	)


def embed( src ):
	img = Image.open( src ).convert( "RGB" )
	tw, th = 400, 232
	ratio = max( tw / img.width, th / img.height )
	img = img.resize( ( round( img.width * ratio ), round( img.height * ratio ) ), Image.LANCZOS )
	left = ( img.width - tw ) // 2
	top = ( img.height - th ) // 2
	img = img.crop( ( left, top, left + tw, top + th ) )
	buf = io.BytesIO()
	img.save( buf, "JPEG", quality=72, optimize=True, progressive=True )
	return "data:image/jpeg;base64," + base64.b64encode( buf.getvalue() ).decode()


def fallback( kind, x, y, w, h ):
	cx, cy = x + w / 2, y + h / 2 - 8
	if kind == "profil":
		return (
			f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#gProfil)"/>'
			f'<text x="{cx}" y="{cy+8}" text-anchor="middle" font-family="{FONT}" font-size="30" '
			f'font-weight="900" fill="#fff" opacity=".95">&lt;/&gt;</text>'
		)
	if kind == "mii":
		return (
			f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#f4f8fb"/>'
			f'<circle cx="{cx}" cy="{cy-4}" r="15" fill="#ffd9b8" stroke="#e8b48c" stroke-width="1.5"/>'
			f'<path d="M{cx-15},{cy-8} Q{cx},{cy-28} {cx+15},{cy-8} Q{cx},{cy-16} {cx-15},{cy-8}Z" fill="#5a3b26"/>'
			f'<circle cx="{cx-5}" cy="{cy-3}" r="1.8" fill="#333"/><circle cx="{cx+5}" cy="{cy-3}" r="1.8" fill="#333"/>'
			f'<path d="M{cx-5},{cy+4} Q{cx},{cy+8} {cx+5},{cy+4}" stroke="#a0522d" stroke-width="1.5" fill="none"/>'
			f'<path d="M{cx-22},{cy+30} Q{cx-20},{cy+12} {cx},{cy+12} Q{cx+20},{cy+12} {cx+22},{cy+30}Z" fill="#4ac0e0"/>'
		)
	if kind == "groupes":
		d = ""
		for i, ( dx, dy ) in enumerate( [ ( -26, -6 ), ( 4, -12 ) ] ):
			sx, sy = cx + dx, cy + dy
			d += f'<rect x="{sx}" y="{sy}" width="24" height="24" rx="5" fill="#fff" stroke="#0091d5" stroke-width="2" transform="rotate({ -12 if i == 0 else 10 } {sx+12} {sy+12})"/>'
			pips = [ ( 6, 6 ), ( 18, 18 ), ( 12, 12 ) ] if i == 0 else [ ( 6, 6 ), ( 18, 6 ), ( 6, 18 ), ( 18, 18 ) ]
			for px, py in pips:
				d += f'<circle cx="{sx+px}" cy="{sy+py}" r="2.2" fill="#0091d5" transform="rotate({ -12 if i == 0 else 10 } {sx+12} {sy+12})"/>'
		return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#eaf7fc"/>' + d
	return ""


def build_tile( title, image_uri, kind ):
	x, y, w, h = M, M, W - 2 * M, H - 2 * M
	shape = tile_path( x, y, w, h )
	inner = tile_path( x + 4, y + 4, w - 8, h - 8, bulge=4, r=10 )
	if image_uri:
		content = f'<image href="{image_uri}" x="{x+4}" y="{y+4}" width="{w-8}" height="{h-8}" preserveAspectRatio="xMidYMid slice"/>'
	else:
		content = fallback( kind, x + 4, y + 4, w - 8, h - 8 )
	label_y = y + h - 26
	return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{title}">
<style>
.shine{{animation:sh 6s ease-in-out infinite}}
@keyframes sh{{0%,70%{{transform:translateX(-260px)}}100%{{transform:translateX(260px)}}}}
@media (prefers-reduced-motion:reduce){{.shine{{animation:none;opacity:0}}}}
</style>
<defs>
<linearGradient id="gProfil" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6c5ce7"/><stop offset="1" stop-color="#4ac0e0"/></linearGradient>
<linearGradient id="gFrame" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#e4e4e4"/></linearGradient>
<linearGradient id="gLabel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".45" stop-color="#fff" stop-opacity=".92"/><stop offset="1" stop-color="#fff" stop-opacity=".97"/></linearGradient>
<linearGradient id="gShine" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="cIn"><path d="{inner}"/></clipPath>
<filter id="fSh" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="1.5" stdDeviation="1.6" flood-color="#000" flood-opacity=".22"/></filter>
</defs>
<path d="{shape}" fill="url(#gFrame)" stroke="#b9bec3" stroke-width="2" filter="url(#fSh)"/>
<g clip-path="url(#cIn)">
{content}
<rect x="{x}" y="{label_y}" width="{w}" height="30" fill="url(#gLabel)"/>
<text x="{W/2}" y="{label_y+19}" text-anchor="middle" font-family="{FONT}" font-size="13.5" font-weight="800" fill="#5b6b7a">{title}</text>
<rect class="shine" x="-60" y="{y}" width="60" height="{h}" fill="url(#gShine)" transform="translate(-260 0)"/>
</g>
<path d="{inner}" fill="none" stroke="#ffffff" stroke-opacity=".9" stroke-width="1.5"/>
</svg>
'''


def build_empty():
	x, y, w, h = M, M, W - 2 * M, H - 2 * M
	shape = tile_path( x, y, w, h )
	stripes = "".join( f'<line x1="{x}" y1="{yy}" x2="{x+w}" y2="{yy}" stroke="#d3d7da" stroke-width="2"/>' for yy in range( y + 6, y + h, 6 ) )
	return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Chaîne vide">
<defs><clipPath id="c"><path d="{shape}"/></clipPath></defs>
<path d="{shape}" fill="#eceef0" stroke="#c9cdd1" stroke-width="2"/>
<g clip-path="url(#c)">{stripes}</g>
</svg>
'''


def build_button( label ):
	bw, bh = 190, 54
	return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{bw}" height="{bh}" viewBox="0 0 {bw} {bh}" role="img" aria-label="{label}">
<defs>
<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#e6e9ec"/></linearGradient>
<filter id="s" x="-10%" y="-20%" width="120%" height="150%"><feDropShadow dx="0" dy="1.5" stdDeviation="1.5" flood-color="#000" flood-opacity=".2"/></filter>
</defs>
<rect x="4" y="4" width="{bw-8}" height="{bh-10}" rx="{(bh-10)/2}" fill="url(#g)" stroke="#b4bbc1" stroke-width="2" filter="url(#s)"/>
<rect x="8" y="8" width="{bw-16}" height="{bh-18}" rx="{(bh-18)/2}" fill="none" stroke="#4ac0e0" stroke-width="1.6"/>
<text x="{bw/2}" y="{bh/2+4}" text-anchor="middle" font-family="{FONT}" font-size="16" font-weight="800" fill="#5b6b7a">{label}</text>
</svg>
'''


def main():
	repo = Path( sys.argv[1] )
	out = Path( __file__ ).resolve().parent.parent / "assets" / "tiles"
	out.mkdir( parents=True, exist_ok=True )
	for name, title, img, kind in CHANNELS:
		uri = embed( repo / img ) if img else None
		( out / f"{name}.svg" ).write_text( build_tile( title, uri, kind ), encoding="utf-8" )
	btn = out.parent / "buttons"
	btn.mkdir( exist_ok=True )
	for name, label in ( ( "portfolio", "Portfolio" ), ( "linkedin", "LinkedIn" ), ( "mail", "Me contacter" ) ):
		( btn / f"{name}.svg" ).write_text( build_button( label ), encoding="utf-8" )
	( out / "empty.svg" ).write_text( build_empty(), encoding="utf-8" )


if __name__ == "__main__":
	main()


def build_about():
	W, H = 860, 300
	chips = [ "BUT Informatique · IUT de Laval", "Alternant · Faure Herman", "Mesure de débit · La Ferté-Bernard" ]
	chip_svg = ""
	for i, c in enumerate( chips ):
		y = 150 + i * 40
		chip_svg += ( f'<rect x="44" y="{y}" width="268" height="30" rx="15" fill="#fff" stroke="#c9d3da"/>'
			f'<circle cx="62" cy="{y+15}" r="5" fill="#4ac0e0"/>'
			f'<text x="76" y="{y+20}" class="c">{c}</text>' )
	blocks = [
		( "En alternance", 36, [
			"Développeur full-stack, de l'embarqué jusqu'au navigateur :",
			"acquisition, temps réel, back-end, interface et déploiement.",
			"Python, Node.js, MQTT, Socket.io, LaTeX, Linux.",
		] ),
		( "À côté", 158, [
			"Mon portfolio façon console de salon sert de terrain de jeu :",
			"casino 3D multijoueur, jeu de course avec éditeur de circuits,",
			"éditeur de Mii.",
		] ),
	]
	blk = ""
	for title, y, lines in blocks:
		h = 44 + len( lines ) * 19
		blk += ( f'<rect x="354" y="{y}" width="462" height="{h}" rx="16" fill="#fff" stroke="#c9d3da"/>'
			f'<rect x="354" y="{y+14}" width="4" height="{h-28}" rx="2" fill="#4ac0e0"/>'
			f'<text x="374" y="{y+24}" class="bt">{title}</text>' )
		for i, l in enumerate( lines ):
			blk += f'<text x="374" y="{y+46+i*19}" class="b">{l}</text>'
	return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="À propos : Alix Corbin, apprenti développeur, alternant chez Faure Herman, étudiant en BUT Informatique à l'IUT de Laval.">
<style>
text{{font-family:{FONT}}}
.n{{font-size:30px;font-weight:900;fill:#2c3e50;letter-spacing:1px}}
.r{{font-size:14px;font-weight:800;fill:#0091d5}}
.c{{font-size:13px;font-weight:800;fill:#5b6b7a}}
.bt{{font-size:15px;font-weight:900;fill:#2c3e50}}
.b{{font-size:13.5px;font-weight:700;fill:#5b6b7a}}
</style>
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#eef1f3"/></linearGradient>
<pattern id="lines" width="6" height="6" patternUnits="userSpaceOnUse"><line x1="0" y1="5.5" x2="6" y2="5.5" stroke="#dfe4e8" stroke-width="1"/></pattern>
</defs>
<rect x="2" y="2" width="{W-4}" height="{H-4}" rx="22" fill="url(#bg)" stroke="#b9bec3" stroke-width="2.5"/>
<rect x="8" y="8" width="{W-16}" height="{H-16}" rx="18" fill="url(#lines)" opacity=".5"/>
<text x="44" y="82" class="n">ALIX CORBIN</text>
<text x="44" y="108" class="r">Apprenti développeur</text>
<text x="44" y="127" class="r">3e année de BUT Informatique</text>
{chip_svg}
<line x1="336" y1="40" x2="336" y2="{H-40}" stroke="#d3d9de" stroke-width="1.5"/>
{blk}
</svg>
'''
