"""Fabrique la version à vendre (dossier vente/) à partir de l'app personnelle (index.html).

L'app personnelle n'est jamais modifiée. Chaque remplacement doit trouver son texte :
si index.html change, le script s'arrête et dit lequel est à revoir.
"""
import hashlib, pathlib, re, shutil, sys

R = pathlib.Path(__file__).resolve().parent.parent
OUT = R / "vente"
src = (R / "index.html").read_text(encoding="utf-8")


def rep(old, new, n=1):
    global src
    c = src.count(old)
    if c != n:
        sys.exit(f"Texte trouvé {c} fois au lieu de {n} : {old[:90]!r}")
    src = src.replace(old, new)


# --- Textes personnels dans la page ---
src = re.sub(r'<meta name="claude:search"[^>]*>\n', "", src)
rep('aria-label="Maiko"', 'aria-label="Chien"')
rep("Fréquent chez un chien comme Maiko.", "Fréquent chez un chien réactif.")
rep("Maiko a 6 ans : demande au vétérinaire", "Demande au vétérinaire")
rep("Le soir, à 20 h, c’est prévu dans sa routine.", "Le soir, c’est prévu dans sa routine.")
rep("Elle se remplit avec la fiche de Maiko (onglet Maiko).", "Elle se remplit avec la fiche de ton chien.")
rep("tu es allée trop vite : reviens", "c’était trop rapide : reviens")
rep("dis-le-moi : ça se travaille aussi.", "parles-en à un professionnel : ça se travaille aussi.")
rep("pour un chien de cette force, il adaptera", "il adaptera")
rep("pour un adulte castré. <span", "pour un adulte castré. Chiot, chien non castré, chienne gestante ou chien malade : demande la ration à ton vétérinaire. <span")
rep("<p>Une journée type : tu pars à 8 h 40 et tu rentres à 18 h. Garde ces heures",
    "<p>Une journée type, calée sur tes heures de départ et de retour. Garde ces heures")
rep('<div id="rtp" class="hint"></div>',
    '<div id="rtp" class="hint"></div><details class="mini"><summary>Régler mes horaires</summary><div><div class="row">'
    '<div><label for="h_dep">Je pars à</label><input id="h_dep" type="time"></div>'
    '<div><label for="h_ret">Je rentre à</label><input id="h_ret" type="time"></div></div></div></details>')
rep("des avis sur un beauceron croisé signalent", "des avis d’acheteurs signalent")
rep("les mâchoires puissantes comme celle d’un staffie", "les mâchoires puissantes")
rep("Taille XL pour ses 30 kg. ", "Choisis la taille selon son poids. ")
rep("Données notées par la propriétaire dans l’app", "Données notées dans l’app")

# L'app déconseille les os (dents cassées) : même conseil partout.
rep("Os à mâcher solide, Kong", "Friandise à mâcher qui ramollit, Kong")
rep("les os à mâcher longue durée", "les friandises à mâcher longue durée")
src = src.replace("un os à mâcher", "une friandise à mâcher")
rep("Si possible : une sortie de 20 à 30 min (", "Une sortie de 20 à 30 min, si possible (")

# --- Prénom du chien partout ---
cut = src.index("<script>\nvar PH=")
head, js = src[:cut], src[cut:]
head = head.replace("Maiko", '<span class="nom">ton chien</span>')
src = head + js
rep("ne lâche jamais Maiko près", "ne lâche jamais \"+esc(NOM())+\" près".replace('"', "'"))
rep('["nom","Prénom","text","Maiko"],["race","Race","text","Croisé staffie × beauceron"],["age","Âge","text","6 ans"],["poids","Poids (kg)","number","30"],["cast","Stérilisation","text","Castré"]',
    '["nom","Prénom","text",""],["race","Race","text",""],["age","Âge","text",""],["poids","Poids (kg)","number",""],["cast","Stérilisation","text",""]')
rep('["dog","Maiko"]', '["dog","Mon chien"]')
rep('"Belle séance. Maiko a appris', '"Belle séance. "+NOMC()+" a appris')
rep("dans la fiche de Maiko, juste", "dans sa fiche, juste")
rep('v("nom","Maiko")', 'v("nom","")')
rep('[v("race","Croisé staffie × beauceron"),v("age","6 ans")].filter(Boolean).join(", ")+". Il peut',
    '([v("race",""),v("age","")].filter(Boolean).join(", ")+". ").replace(/^\\. /,"")+"Il peut')
rep('g("nom","Maiko")', 'g("nom","")')
rep('esc([g("race","Croisé staffie × beauceron"),g("age","6 ans"),g("poids","30")?g("poids","30").replace(".",",")+" kg":"",g("cast","Castré")].filter(Boolean).join(" · "))+" · bilan du "+fdate(new Date())',
    'esc([g("race",""),g("age",""),g("poids","")?g("poids","").replace(".",",")+" kg":"",g("cast",""),"bilan du "+fdate(new Date())].filter(Boolean).join(" · "))')
rep("Idéal pour Maiko", "Lieu idéal")
rep('"Super, un bon coin de plus pour Maiko."', '"Super, un bon coin de plus."')
rep('les progrès de Maiko."', 'ses progrès."')
rep('S.dog.nom:"Maiko")', 'S.dog.nom:"")')
rep('"Sauvegarde restaurée. Bon retour, Maiko !"', '"Sauvegarde restaurée. Bon retour !"')
rep("save();urg();walker()}});", "save();urg();walker();names()}});")

# --- Lieux : pas de suggestions locales ---
src, n = re.subn(r"var SUG=\[.*?\];\n", "var SUG=[];\n", src, count=1, flags=re.S)
assert n == 1
src = src.replace("seedRouen", "seeded")

# --- Horaires réglables ---
rep("function routine(){", """var OFF=[-85,-75,-35,-15,0,null,0,15,60,90,120,240];
function hm(s,def){var m=/^(\\d+):(\\d+)$/.exec(s||"");return m?+m[1]*60+ +m[2]:def}
function setHours(){var d=hm(S.dep,520),r=hm(S.ret,1080);OFF.forEach(function(o,i){if(o===null)return;var t=Math.min((i<5?d:r)+o,1435);RT[i][0]=Math.floor(t/60)+" h "+String(t%60).padStart(2,"0")});
var p=function(t){return String(Math.floor(t/60)).padStart(2,"0")+":"+String(t%60).padStart(2,"0")};$("h_dep").value=p(d);$("h_ret").value=p(r)}
["h_dep","h_ret"].forEach(function(k){$(k).onchange=function(){var d=hm($("h_dep").value,0),r=hm($("h_ret").value,0);if(d<300||d>720||r<780||r>1260){toast("Choisis un départ entre 5 h et midi, et un retour entre 13 h et 21 h.");setHours();return}S.dep=$("h_dep").value;S.ret=$("h_ret").value;save();routine();renderToday()}});
function routine(){setHours();""")

# --- Version complète ---
LOCK = ('<div class="card lock" data-lock><h3>🔒 {t}</h3><p style="margin:0">{p}</p>'
        '<button class="main" data-go>Voir la version complète</button></div>')
rep('<div class="card"><h3>Le plan voiture, pas à pas</h3>',
    LOCK.format(t="Le plan voiture, pas à pas", p="8 étapes pour passer de la voiture à l’arrêt aux trajets du quotidien, à son rythme.")
    + '<div class="card" data-full><h3>Le plan voiture, pas à pas</h3>')
rep('<div id="lieux">', '<div id="lieux">'
    + LOCK.format(t="Mon carnet de lieux", p="Note tes coins calmes, leurs bonnes heures et leur fréquentation. L’app te montre où ton chien reste le plus calme.")
    + "<div data-full>")
rep('accept=".json,application/json" hidden></div>\n</div></section>\n<section id="dog">',
    'accept=".json,application/json" hidden></div>\n</div></div></section>\n<section id="dog">')
rep('<section id="today">', '<section id="today"><div class="card sun" id="hello" hidden><h3>Bienvenue !</h3>'
    '<label for="hi_n">Comment s’appelle ton chien ?</label><input id="hi_n" type="text" maxlength="30" autocomplete="off">'
    '<button class="main" id="hi_ok">Commencer</button><p class="hint">Cette app est un outil de suivi et d’information. Elle ne remplace pas un vétérinaire ni un professionnel du comportement. Si ton chien a déjà mordu ou si tu as peur, commence par consulter.</p></div>')
rep('<section id="know">', '<section id="know"><div class="card sun" id="full"><div data-lock><h3>Version complète</h3>'
    '<p style="margin:0"><b class="prix" style="font:700 30px var(--h);color:#FFE45C"></b> une seule fois, sans abonnement.</p>'
    '<ul style="padding-left:20px;margin:10px 0"><li>Les phases 3 à 7 du plan</li><li>Les exercices : laisse, vol d’objets, rappel</li><li>Le plan voiture, pas à pas</li><li>Le carnet de lieux calmes</li><li>Le bilan pour le vétérinaire</li></ul>'
    '<a class="main" id="buy" hidden rel="noopener">Acheter</a><p class="hint" id="soon">Bientôt disponible.</p>'
    '<label for="code">J’ai un code</label><input id="code" type="text" placeholder="CHIEN-XXXX-XXXX" autocomplete="off" autocapitalize="characters"><button class="sec" id="code_ok" style="width:100%;margin-top:10px">Débloquer</button></div>'
    '<div data-full><h3>Version complète débloquée</h3><p style="margin:0">Merci ! Garde ton code : il te servira si tu changes de téléphone.</p></div></div>')
rep("</style>", "[hidden]{display:none!important}a.main{display:block;text-align:center;text-decoration:none;margin-top:12px;border-radius:999px;padding:14px;background:#FFE45C;color:#140B2E;font:700 17px var(--h)}input[type=time]{width:100%;padding:11px 12px;border-radius:12px;border:2px solid var(--line);background:rgba(0,0,0,.25);color:var(--ink);font:16px var(--f)}#code{text-transform:uppercase}\n</style>")
rep("PH.forEach(function(p,i){var c=\"\";p.cr", "PH.forEach(function(p,i){if(i>2&&!S.full){tot+=p.cr.length;p.cr.forEach(function(x,j){if(S.done[i+\"-\"+j])ok++});h+='<details><summary>🔒 '+esc(p.t)+\"<small>\"+esc(p.w)+\" · version complète</small></summary><div class=\\\"body\\\"><p style=\\\"margin:0\\\">\"+esc(p.o)+'</p><button class=\"main\" data-go>Voir la version complète</button></div></details>';return}var c=\"\";p.cr")
rep('if(!$("skl"))return;', 'if(!$("skl"))return;if(!S.full){$("skl").innerHTML=\'<p style="margin:0 0 4px">🔒 Marcher sans tirer, le vol d’objets et le rappel, pas à pas.</p><button class="main" data-go>Voir la version complète</button>\';return}')
rep('$("e_go").onclick=function(){show("plan")', 'if(p>2&&!S.full)$("e_p").innerHTML="<p style=\\"margin:0\\">"+esc(ph.o)+"</p><p class=\\"hint\\">Bravo, tu as terminé les phases gratuites. La suite est dans la version complète.</p>";$("e_go").onclick=function(){show("plan")')
rep('$("rp_o").onclick=report;', '$("rp_o").onclick=function(){if(S.full)report();else go("complet")};')
rep('noter:["today","qlog"]', 'complet:["know","full"],noter:["today","qlog"]')
rep("S=blank();save();$(\"wipe\")", "var fl=S.full;S=blank();if(fl)S.full=fl;save();$(\"wipe\")")
rep("S=Object.assign(blank(),PEND);", "var fl=S.full;S=Object.assign(blank(),PEND);if(fl)S.full=fl;")
rep("function renderAll(){", """function NOM(){return((S.dog&&S.dog.nom)||"").trim()||"ton chien"}
function NOMC(){var n=NOM();return n.charAt(0).toUpperCase()+n.slice(1)}
function names(){[].forEach.call(document.querySelectorAll(".nom"),function(e){e.textContent=NOM()});var n=((S.dog&&S.dog.nom)||"").trim(),b=$("tabs").querySelector('[data-t="dog"]');if(b)b.lastChild.nodeValue=n&&n.length<11?n:"Mon chien";$("hello").hidden=!!n}
function locks(){[].forEach.call(document.querySelectorAll("[data-lock]"),function(e){e.hidden=!!S.full});[].forEach.call(document.querySelectorAll("[data-full]"),function(e){e.hidden=!S.full});$("rp_o").textContent=(S.full?"":"🔒 ")+"Préparer le bilan"}
var BQ=window.BOUTIQUE||{};$("full").querySelector(".prix").textContent=BQ.prix||"";if(BQ.lien){$("buy").href=BQ.lien;$("buy").hidden=false;$("soon").hidden=true}
document.addEventListener("click",function(e){if(e.target.closest("[data-go]"))go("complet")});
$("hi_ok").onclick=function(){var n=$("hi_n").value.trim();if(!n){$("hi_n").focus();return}S.dog.nom=n;save();renderAll();toast("Bienvenue à vous deux !")};
$("code_ok").onclick=function(){var c=$("code").value.toUpperCase().replace(/[^A-Z0-9]/g,"");if(!c){$("code").focus();return}if(!window.crypto||!crypto.subtle){toast("Ouvre l’app dans un navigateur récent pour entrer ton code.");return}
crypto.subtle.digest("SHA-256",new TextEncoder().encode(c)).then(function(b){var h=[].map.call(new Uint8Array(b),function(x){return(x<16?"0":"")+x.toString(16)}).join("");if((BQ.codes||[]).indexOf(h)<0){toast("Ce code n’est pas reconnu. Vérifie les lettres et les chiffres.");return}S.full=1;save();$("code").value="";renderAll();toast("Version complète débloquée, merci !")})};
function renderAll(){names();locks();""")
rep("<script>\nvar PH=", '<script src="../boutique.js"></script>\n<script>\nvar PH=')

if "Maiko" in src or "staffie" in src or "Rouen" in src:
    sys.exit("Il reste un texte personnel : " + ", ".join(w for w in ("Maiko", "staffie", "Rouen") if w in src))

# --- Écriture ---
shutil.rmtree(OUT, ignore_errors=True)
app = OUT / "app"
app.mkdir(parents=True)
(app / "index.html").write_text(src, encoding="utf-8")
for d in ("icons", "fonts"):
    shutil.copytree(R / d, app / d)
shutil.copy(R / "manifest.webmanifest", app)
shutil.copy(R / "commerce/boutique.js", OUT)
shutil.copy(R / "commerce/page.html", OUT / "index.html")
shutil.copytree(R / "commerce/images", OUT / "images")
sw = (R / "sw.js").read_text(encoding="utf-8")
sw, n = re.subn(r'const VERSION = "[^"]*"', f'const VERSION = "vente-{hashlib.sha256(src.encode()).hexdigest()[:10]}"', sw)
assert n == 1
old = "  // Polices, icônes : cache d'abord."
assert sw.count(old) == 1
sw = sw.replace(old, """  // Réglages de vente (prix, codes) : réseau d'abord.
  if (req.url.endsWith("/boutique.js")) {
    e.respondWith(
      fetch(req)
        .then((res) => { const copy = res.clone(); caches.open(VERSION).then((c) => c.put("../boutique.js", copy)); return res; })
        .catch(() => caches.match("../boutique.js"))
    );
    return;
  }
""" + old).replace('const FILES = [\n', 'const FILES = [\n  "../boutique.js",\n')
(app / "sw.js").write_text(sw, encoding="utf-8")
print("vente/ prêt")
