# writes index.html from one list of texts, so Italian and English stay in step
import hashlib,json,os,re
# the address of the style and script changes with their content, so a browser never mixes an old copy with a new page
STAMP=True
stamp=lambda f:f+'?v='+hashlib.sha256(open(f,'rb').read()).hexdigest()[:8] if STAMP else f
# company data: leave '' until it is known. What is empty does not appear on the site.
COMPANY=dict(tel='',mail='',address='Via Visconti Venosta, 95<br>12042 Bandito (CN)',hours=('',''),vat='',privacy='')  # hours: Italian and English; privacy: address of the privacy page
WAY='https://www.google.com/maps/dir/?api=1&amp;destination=Via+Visconti+Venosta+95%2C+12042+Bandito+CN%2C+Italia'
# projects: (image, name, sector and year in Italian, in English). While the list is empty, the Projects pages and links are hidden.
PROJECTS=[]
# True lets search engines list the site
PUBLIC=False
T={}
# company facts under the opening: label, fact, one line of explanation
FACTS=[('years',('Esperienza','Experience'),('Dal 2007','Since 2007'),('Attività continuativa nella costruzione metalmeccanica e impiantistica','Continuous work in metal and plant construction')),
('work',('Lavorazioni','Processes'),('Saldatura e meccanica','Welding and machining'),('Saldature di precisione e lavorazioni meccaniche secondo disegno','Precision welding and machining to drawing')),
('metals',('Materiali','Materials'),('Inox, alluminio e leghe','Stainless, aluminium and alloys'),('Lavorazione di acciaio inox, alluminio, ferro, ghisa e altri materiali','We work stainless steel, aluminium, carbon steel, cast iron and other materials')),
('fields',('Settori','Sectors'),('Applicazioni critiche','Critical applications'),('Realizzazioni per settori industriali ad alte esigenze igieniche e strutturali','Built for industries with high hygienic and structural demands'))]
# text for people who cannot see an image, in both languages
def alt(k,it,en,attr='alt'):
    T[k]=en;return f'{attr}="{it}" data-a="{k}"'
def t(k,it,en,tag='',a=''):
    T[k]=en;return f'<{tag} data-t="{k}"{a}>{it}</{tag}>' if tag else f'<span data-t="{k}">{it}</span>'
nav=[('azienda','Azienda','Company'),('settori','Settori','Sectors'),('servizi','Servizi','Services'),('progetti','Progetti','Projects'),('contatti','Contatti','Contact')]
if not PROJECTS: nav=[x for x in nav if x[0]!='progetti']
URL=lambda i:'galleria.html' if i=='progetti' else f'{i}.html' if i in('settori','servizi','contatti') else f'index.html#{i}'
N=lambda p:''.join(t(p+i,a,b,'a',f' href="{URL(i)}"') for i,a,b in nav)
LOGO='<a class="logo" href="index.html" aria-label="GTmec"><b>GT<small>MEC.</small></b></a>'
# hero: one automatic animation in a loop, from the drawing to the plant. Each layer shows what is built and, as lines, what is still missing
LAYERS=('draw','frame','pipes','tanks','filters','plant')
pics=''.join(f'<div class="l-{n}"><img src="img/c-{n}.webp" alt="">'+(f'<img src="img/c-{n}.svg" alt="">' if n!='plant' else '')+'</div>' for n in LAYERS)
# sector: id, name, what the picture on the Sectors page shows, link
sec=[
('alimentare','Alimentare','Food','Struttura di un nastro trasportatore in acciaio inox, con cordoni di saldatura in vista','Stainless steel conveyor structure with exposed weld beads','Scopri il settore alimentare','Explore the food sector'),
('farmaceutico','Farmaceutico','Pharmaceutical','Dosatore industriale con piccoli tubi in acciaio inox e curve saldate','Industrial dosing unit with small stainless steel tubes and welded elbows','Scopri il settore farmaceutico','Explore the pharmaceutical sector'),
('energetico','Energetico','Energy','Tre condotte in acciaio con valvole flangiate e giunti saldati','Three steel pipelines with flanged valves and welded joints','Scopri il settore energetico','Explore the energy sector'),
('acque','Trattamento acque','Water treatment','Telaio di osmosi inversa con contenitori per membrane e collettori saldati','Reverse osmosis frame with membrane housings and welded manifolds','Scopri il trattamento acque','Explore water treatment')]
# the weld that runs down the Sectors page: name, width, height, path. The picture seam-<name>.webp follows the same path
SEAM=[('wide',1440,4180,'M800.0 -10.0C800.0 9.9 800.0 19.9 800.0 33.1C800.0 392.8 622.2 430.3 548.0 790.0C522.0 916.0 522.0 1042.0 548.0 1168.0C605.1 1444.7 834.9 1413.3 892.0 1690.0C918.0 1816.0 918.0 1942.0 892.0 2068.0C834.9 2344.7 605.1 2313.3 548.0 2590.0C522.0 2716.0 522.0 2842.0 548.0 2968.0C605.1 3244.7 834.9 3213.3 892.0 3490.0C918.0 3616.0 918.0 3742.0 892.0 3868.0C874.1 3954.8 856.0 3998.2 856.0 4085.0'),
('phone',390,3190,'M355.0 -10.0C355.0 51.9 355.0 103.8 355.0 173.0C355.0 348.8 44.6 374.2 35.0 550.0C27.2 693.3 27.2 836.7 35.0 980.0C42.4 1115.2 347.6 1104.8 355.0 1240.0C362.8 1383.3 362.8 1526.7 355.0 1670.0C347.6 1805.2 42.4 1794.8 35.0 1930.0C27.2 2073.3 27.2 2216.7 35.0 2360.0C42.4 2495.2 347.6 2484.8 355.0 2620.0C362.8 2763.3 362.8 2906.7 355.0 3050.0C353.0 3086.0 350.0 3104.0 350.0 3140.0')]
# what each sector asks of a weld. Keep only what the workshop really does and checks
NEED={'alimentare':('Saldature sanitarie a piena penetrazione per le parti a contatto con il cibo. Strutture, telai e carterature per <span class="nb">macchine e impianti</span>','Full-penetration sanitary welds for parts in contact with food. Structures, frames and guards for machines and plants'),
'farmaceutico':('Saldature con flussaggio inerte, <span class="nb">micro-rugosità</span> controllata (Ra) e passivazione','Inert-gas purged welds, controlled <span class="nb">micro-roughness</span> (Ra) and passivation'),
'energetico':('Resistenza a fatica termica, cicli di pressione e sollecitazioni strutturali continue','Resistance to thermal fatigue, pressure cycling and continuous structural loads'),
'acque':('Tenuta alla corrosione interstiziale, ai cloruri e agli agenti chimici aggressivi','Resistance to crevice corrosion, chlorides and aggressive chemical agents')}
facts='\n'.join(f'<div><dt>0{n} / {t("f-"+k,*l)}</dt>{t("f-"+k+"-d",*d,"dd",' class="val"')}{t("f-"+k+"-p",*p,"dd")}</div>' for n,(k,l,d,p) in enumerate(FACTS,1))
ANG=(-43,-14,14,43)
on=lambda n:' on' if n==0 else ''
NAMES=''.join(f'<li class="on-arc{on(n)}" style="--a:{ANG[n]}deg" data-a="{ANG[n]}"><i></i><a href="settori.html#{x[0]}" aria-describedby="say-{x[0]}">{t(x[0],x[1],x[2])}</a></li>' for n,x in enumerate(sec))
SAY=''.join(f'<div class="say{on(n)}">'+t(x[0]+'-p',*NEED[x[0]],'p',' id="say-'+x[0]+'"')+f'<a class="link" href="settori.html#{x[0]}">'+t('go-'+x[0],x[5],x[6])+'</a></div>' for n,x in enumerate(sec))
# service: id, picture, name, sentence, detail label, detail
do=[('lavorazione','mech.webp','Lavorazione e finitura','Machining and finishing','Componenti meccanici in inox, alluminio, ghisa, ferro, ottone, bronzo, leghe e materiali plastici','Mechanical components in stainless steel, aluminium, cast iron, carbon steel, brass, bronze, alloys and plastics',('Materiali','Materials'),('Acciaio inox, alluminio, ghisa, ferro, ottone, bronzo, leghe, materiali plastici','Stainless steel, aluminium, cast iron, carbon steel, brass, bronze, alloys, plastics')),
('saldatura','weld.webp','Saldatura TIG-MIG','TIG-MIG welding','Su acciaio inox, alluminio, ghisa e ferro','On stainless steel, aluminium, cast iron and carbon steel',('Materiali','Materials'),('Acciaio inox, alluminio, ghisa, ferro','Stainless steel, aluminium, cast iron, carbon steel')),
('costruzione','tank3.webp','Costruzione','Construction','Costruzione e montaggio su disegno del cliente','Construction and assembly to the customer’s drawing',('Costruiamo','We build'),('Componenti, strutture e tubazioni','Components, frames and pipework'))]
PIC={'lavorazione':('Flange lavorate in acciaio inox','Machined stainless steel flanges'),'saldatura':('Primo piano di un cordone di saldatura TIG su acciaio inox','Close-up of a TIG weld bead on stainless steel'),'costruzione':('Serbatoio, pompe e tubazioni in acciaio inox','Stainless steel tank, pumps and pipework')}
rows=[('adr','Sede','Address',COMPANY['address'])]
if COMPANY['tel']: rows.append(('tel','Telefono','Phone',f'<a href="tel:{re.sub(r"[^+0-9]","",COMPANY["tel"])}">{COMPANY["tel"]}</a>'))
if COMPANY['mail']: rows.append(('mail','Email','Email',f'<a href="mailto:{COMPANY["mail"]}">{COMPANY["mail"]}</a>'))
if not COMPANY['tel'] and not COMPANY['mail']: rows.append(('tm','Telefono ed email','Phone and email',t('wait','In aggiornamento','Coming soon')))
if COMPANY['hours'][0]: rows.append(('hrs','Orari','Opening hours',t('hours',*COMPANY['hours'])))
INFO='<dl>'+''.join(f"<div>{t('c'+k,x,y,'dt')}<dd>{v}</dd></div>" for k,x,y,v in rows)+'</dl>'
ROBOTS='' if PUBLIC else '\n<meta name="robots" content="noindex">'
QUOTE=('Richiedete un preventivo','Request a quote')
HOMEPROJ=f'''<section class="band mid work" id="progetti">
<div class="far"><img loading="lazy" src="img/{PROJECTS[0][0]}" alt="{PROJECTS[0][1]}"></div>
<div class="near"><img loading="lazy" src="img/detail.webp" {alt('a-weld','Primo piano di una saldatura TIG su una curva di tubo in acciaio inox','Close-up of a TIG weld on a stainless steel elbow')}></div>
<div class="head">{t('prj','Progetti','Projects','h2')}{t('prjp','L’impianto e il suo dettaglio','The plant and its detail','p')}</div>
<div class="fact"><strong>{PROJECTS[0][1]}</strong>{t('ps0',*PROJECTS[0][2:4])}</div>
{t('gal','Vai alla galleria','Go to the gallery','a',' class="link" href="galleria.html"')}
</section>

''' if PROJECTS else ''
h=f'''<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<title>GTmec: dal disegno all’impianto</title>{ROBOTS}
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="Lavorazione dell’acciaio inox, saldature TIG e componenti su disegno per l’industria.">
<meta name="theme-color" content="#0a1420">
<link rel="preload" href="fonts/hanken-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{stamp('style.css')}">
<noscript><style>.pic .l-plant{{-webkit-mask:none;mask:none}}</style></noscript>
</head>
<body id="top">
{t('skip','Vai al contenuto','Skip to content','a',' class="skip" href="#azienda"')}
<header>
{LOGO}
<button id="menu" type="button" aria-expanded="false" aria-controls="nav">Menu</button>
<nav id="nav" aria-label="Principale">{N('n-')}<div class="lang" role="group" aria-label="Lingua / Language"><button type="button" data-l="it" lang="it" aria-label="Italiano" aria-pressed="true">IT</button><button type="button" data-l="en" lang="en" aria-label="English" aria-pressed="false">EN</button></div></nav>
</header>
<main>
<section class="hero">
<h1 class="logo" aria-label="GTmec"><b>GT<small>MEC.</small></b></h1>
{t('sub','Componenti, strutture e tubazioni in acciaio inox per l’industria','Stainless steel components, frames and pipework for industry','p',' class="sub"')}
<div class="pic" role="img" {alt('a-hero','Un impianto con serbatoi, pompe e tubazioni in acciaio inox che passa dal disegno al metallo','A plant with stainless steel tanks, pumps and pipework, going from drawing to metal','aria-label')}>{pics}</div>
{t('send',*QUOTE,'a',' class="btn" href="#contatti"')}
</section>

<section class="band light who" id="azienda">
{t('who','Azienda','Company','h2',' class="sr"')}
<dl class="facts">
{facts}
</dl>
</section>

<section class="run mid" id="settori">
<div class="band sectors" style="--at:-43">
<div class="pipe" aria-hidden="true"><img src="img/pipe.webp" width="1800" height="1800" alt="" loading="lazy"></div>
<div class="talk">
{t('sec','I settori in&nbsp;cui&nbsp;lavoriamo','The sectors we work in','h2')}
<div class="says">{SAY}</div>
</div>
<ul>{NAMES}</ul>
<b class="mark" aria-hidden="true"></b>
</div>
</section>

<section class="run light" id="servizi">
<div class="band light services">
{t('do','Servizi','Services','h2')}
<ul>{''.join(f'<li class="svc{" on" if n==0 else ""}"><a href="servizi.html#{x[0]}"><span class="cut"><img loading="lazy" src="img/{x[1]}" {alt('a-'+x[0],*PIC[x[0]])}></span><span class="cap"><strong>{t("v-"+x[0],x[2],x[3])}</strong>{t("v-"+x[0]+"-p",x[4],x[5])}</span></a></li>' for n,x in enumerate(do))}</ul>
</div>
</section>

{HOMEPROJ}<section class="band dark visit" id="contatti">
<img class="back" loading="lazy" src="img/pipes3.webp" alt="">
{t('con','Contatti','Contact','h2',' class="sr"')}
<div class="card"><div class="logo" role="img" aria-label="GTmec"><b>GT<small>MEC.</small></b></div>
{INFO}
{t('allc','Contatti e mappa','Contact and map','a',' class="link" href="contatti.html"')}</div>
<nav aria-label="Scoprite il sito / Explore the site">{''.join(f'<a href="{URL(k)}">{t("x-"+k,x,y)}<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M3 16h25M19 7l9 9-9 9"/></svg></a>' for k,x,y in nav if k!='contatti')}</nav>
</section>
</main>
<footer>
<div>{LOGO}</div>
<!--menu--><nav aria-label="Piè di pagina">{N('b-')}</nav><!--/menu-->
<p><span>GTmec</span>{f"<span>{t('vat','Partita IVA:','VAT number:')} {COMPANY['vat']}</span>" if COMPANY['vat'] else ''}{t('priv','Informativa privacy','Privacy policy','a',f' href="{COMPANY["privacy"]}"') if COMPANY['privacy'] else ''}{t('ill','Immagini 3D illustrative','Illustrative 3D images','span')}</p>
</footer>
<script id="en" type="application/json">EN_JSON</script>
<script src="{stamp('script.js')}"></script>
</body>
</html>
'''
def write(name,html,title_en):
    html=re.sub(r'<!--menu-->.*?<!--/menu-->\n','',html) if name=='index.html' else re.sub(r'<!--/?menu-->','',html)
    keys=set(re.findall(r'data-[ta]="([^"]+)"',html))
    D={k:v for k,v in T.items() if k in keys};D['title']=title_en
    open(name,'w').write(html.replace('EN_JSON',json.dumps(D,ensure_ascii=False).replace('</','<\\/')))
write('index.html',h,'GTmec: from drawing to plant')
body=f'''<section class="dark seam">
<div class="stage">
{''.join(f'<svg class="on-{n}" viewBox="0 0 {w} {hh}" aria-hidden="true"><path d="{d}"/></svg>' for n,w,hh,d in SEAM)}
<div class="open">{t('st','Settori','Sectors','h1')}{t('stp','Realizziamo componenti, strutture e tubazioni per l’industria alimentare, farmaceutica, energetica e <span class="nb">del trattamento</span> acque','We build components, frames and pipework for the food, pharmaceutical, energy and water treatment industries','p',' class="lead"')}</div>
'''
for n,(k,a,b,c,d,l1,l2) in enumerate(sec):
    body+=f'''<section class="job" id="{k}" style="--n:{n}">
<img src="img/s-{k}.webp" srcset="img/s-{k}-800.webp 800w, img/s-{k}.webp 1400w" sizes="(max-width:760px) 100vw, 63vw" width="1400" height="1400"{' loading="lazy"' if n else ''} {alt('a-'+k,c,d)}>
<div>{t(k,a,b,'h2')}{t(k+'-p',*NEED[k],'p',' class="lead"')}</div>
</section>
'''
body+='''<picture class="bead"><source media="(max-width:760px)" srcset="img/seam-phone.webp"><img src="img/seam-wide.webp" alt=""></picture>
<i class="spark"></i>
</div>
</section>
'''
i=h.index('<main>')+6;j=h.index('</main>')
p=h[:i]+body+h[j:]
p=p.replace('<title>GTmec: dal disegno all’impianto</title>','<title>GTmec: i settori</title>').replace('href="#azienda">Vai','href="#alimentare">Vai')
p=re.sub(r'(name="claude:search" content=")[^"]*',r'\1Sectors page of the GTmec website, in Italian and English. Four industries: food, pharmaceutical, energy and water treatment, each with a large welded steel component. One TIG weld runs down the page with the scroll and joins them.',p)
write('settori.html',p,'GTmec: sectors')

# Servizi: the journey of one joint. The scroll closes the pipe, fills it with argon and welds it
def pic(f,w,h,sizes,k=None,it='',en='',small=1280,eager=False,cls=''):
    a=alt(k,it,en) if k else 'alt=""'
    return f'<img{f' class="{cls}"' if cls else ''} src="img/{f}.webp" srcset="img/{f}-{small}.webp {small}w, img/{f}.webp {w}w" sizes="{sizes}" width="{w}" height="{h}"{"" if eager else ' loading="lazy"'} {a}>'
def notes(k,rows,cls):return f'<ol class="{cls}">'+''.join(f'<li>{t(f"{k}{n}",x[0],x[2],"strong")}{t(f"{k}{n}p",x[1],x[3],"span")}</li>' for n,x in enumerate(rows))+'</ol>'
PREP=[('Taglio a squadro','I due bordi si toccano su tutto il giro','Square cut','The two edges touch all the way round'),
('Sbavatura e pulizia','Si tolgono bava, olio e polvere, che sporcano il bagno','Deburring and cleaning','Burrs, oil and dust are removed, because they dirty the weld pool'),
('Allineamento','I pezzi si fissano con piccoli punti di saldatura','Alignment','The pieces are held by small tack welds')]
PURGE=[('Chiudere','Due tamponi isolano il tratto di tubo intorno al giunto','Close','Two plugs isolate the pipe around the joint'),
('Riempire','L’argon entra dal basso, perché pesa più dell’aria','Fill','Argon enters from below, because it is heavier than air'),
('Espellere','L’aria esce dall’alto, spinta dall’argon','Push out','Air leaves from above, pushed by the argon'),
('Saldare','Il gas continua a scorrere finché il cordone si raffredda','Weld','Gas keeps flowing until the bead has cooled')]
TIG=[('Elettrodo di tungsteno','Porta l’arco e non si consuma','Tungsten electrode','Carries the arc and is not consumed'),
('Argon','Scende dall’ugello e tiene lontana l’aria','Argon','Flows from the nozzle and keeps air away'),
('Arco elettrico','Fonde i bordi in un punto piccolo e preciso','Electric arc','Melts the edges in a small, precise spot'),
('Bagno di fusione','Il metallo liquido unisce i due pezzi','Weld pool','The liquid metal joins the two pieces'),
('Bacchetta d’apporto','Aggiunge metallo quando il giunto lo richiede','Filler rod','Adds metal when the joint needs it'),
('Cordone','Il metallo solidificato, a onde regolari','Weld bead','The solid metal, with even ripples')]
ORB=[('Tubo','Resta fermo per tutta la saldatura','Tube','Stays still during the whole weld'),
('Anello rotante','Porta l’elettrodo intorno al tubo','Rotating ring','Carries the electrode around the tube'),
('Elettrodo','Compie il giro completo a distanza costante','Electrode','Makes a full turn at a constant distance'),
('Camera chiusa','Piena di argon, protegge il giunto da ogni lato','Closed chamber','Full of argon, it protects the joint on every side'),
('Cordone','Si chiude sul punto di partenza','Weld bead','Closes on its starting point')]
PIECES=[('sheet','Lamiere','Giunti testa a testa, d’angolo e a T. Punti di fissaggio e tratti alternati limitano la deformazione.','Sheet metal','Butt, corner and T joints. Tack welds and alternating runs limit distortion.','Cordoni d’angolo TIG tra tre lamiere in acciaio inox','TIG fillet welds between three stainless steel sheets'),
('pipes','Tubi','Giunti tra tubi, curve, flange e innesti. Piena penetrazione, con argon anche all’interno.','Pipes','Joints between pipes, elbows, flanges and branches. Full penetration, with argon on the inside too.','Tubo in acciaio inox con un giunto testa a testa, un innesto e una flangia saldati','Stainless steel pipe with a welded butt joint, branch and flange'),
('frame','Telai','Nodi di tubolari e profili. Misure e squadro si fissano prima di chiudere i cordoni.','Frames','Joints of square tubes and profiles. Dimensions and squareness are set before the beads are closed.','Nodo di un telaio in tubolare quadro con fazzoletto e piastra saldati','Corner of a square tube frame with a welded gusset')]
FINISH=[('satin','Satinatura','Abrasivi fini passati in una sola direzione tolgono i segni di lavorazione e danno una grana uniforme.','Per superfici a vista o da pulire spesso','Satin finish','Fine abrasives, moved in one direction, remove machining marks and leave an even grain.','For visible surfaces, or surfaces cleaned often'),
('pick','Decapaggio chimico','Una soluzione acida scioglie gli ossidi e gli aloni lasciati dal calore. Dopo il risciacquo l’inox torna a proteggersi dalla corrosione.','Dopo la saldatura dell’acciaio inox','Chemical pickling','An acid solution dissolves the oxides and stains left by heat. After rinsing, stainless steel protects itself from corrosion again.','After welding stainless steel'),
('blast','Sabbiatura','Un getto di abrasivo pulisce tutta la superficie e la rende opaca. Per l’inox si usa abrasivo che non ha mai toccato il ferro.','Per pezzi grandi, forme complesse o come fondo per la vernice','Sandblasting','A jet of abrasive cleans the whole surface and makes it matt. For stainless steel the abrasive must never have touched iron.','For large pieces, complex shapes, or as a base for paint')]
STEPS=[('preparazione','Preparazione','Preparation'),('flussaggio','Flussaggio','Purging'),('saldatura','Saldatura TIG','TIG welding'),('finitura','Finitura','Finishing')]
WIDE='(max-width:760px) 210vw, 100vw'
# where each part of the torch is in the photo, and where its number stands (2400 x 1300)
SPOTS=[((1117,745),(800,665)),((1040,470),(740,470)),((1140,812),(1400,930)),((1090,890),(1090,1090)),((1600,824),(1600,1005)),((640,818),(640,1005))]
RING=[(1,(516,730),(62,790)),(2,(428,545),(62,480)),(4,(910,578),(1338,480)),(5,(904,745),(1338,790))]
def spot(n,p,q):
    dx,dy=q[0]-p[0],q[1]-p[1];d=(dx*dx+dy*dy)**.5
    return f'<g><path d="M{p[0]} {p[1]}L{q[0]} {q[1]}"/><circle class="end" cx="{p[0]}" cy="{p[1]}" r="5"/><circle cx="{q[0]}" cy="{q[1]}" r="30"/><text x="{q[0]}" y="{q[1]}">{n}</text></g>'
LAY=lambda f,cls:pic(f,2560,800,WIDE,cls=cls,eager=cls in('l-left','l-right'))
body=f"""<section class="dark joint">
<i id="preparazione"></i><i id="flussaggio"></i>
<div class="hold">
<div class="tell">{t('sv','Servizi','Services','h1')}
{t('svp','Saldatura TIG manuale e orbitale su lamiere, tubi e telai, fino alla finitura della superficie','Manual and orbital TIG welding of sheet metal, pipes and frames, through to the surface finish','p',' class="lead"')}
<nav aria-label="Servizi / Services">{''.join(t('h-'+k,x,y,'a',f' href="#{k}"') for k,x,y in STEPS)}</nav></div>
{notes('pr',PREP,'say3')}
<div class="tube" role="img" {alt('a-joint','Due tubi in acciaio inox accostati. In sezione si vedono i due tamponi, l’argon che riempie il tubo e il cordone TIG sul giunto','Two stainless steel pipes brought together. The section shows the two plugs, the argon filling the pipe and the TIG bead on the joint','aria-label')}>
{LAY('j-left','l-left')}{LAY('j-right','l-right')}{LAY('j-tack','l-tack')}{LAY('j-open','l-open')}{LAY('j-weld','l-weld')}{LAY('j-gas','l-gas')}{LAY('j-done','l-done')}
{pic('j-torch',1280,800,'(max-width:760px) 105vw, 50vw',small=640,cls='l-torch')}<i class="glow"></i></div>
<div class="tell two">{t('fl','Flussaggio nei tubi','Purging inside pipes','h2')}
{t('flp','Mentre si salda all’esterno, l’argon riempie il tubo. Senza ossigeno il rovescio del cordone non si ossida e la parete interna resta liscia.','While the outside is welded, argon fills the pipe. Without oxygen the back of the bead does not oxidise and the inner wall stays smooth.','p',' class="lead"')}</div>
{notes('pu',PURGE,'say4')}
</div>
</section>
<section class="dark torch" id="saldatura">
<div class="view">{pic('s-tig',2400,1300,'(max-width:760px) 200vw, 100vw','a-tig','Saldatura TIG vista da vicino: torcia, arco, bagno di fusione, bacchetta d’apporto e cordone','Close view of TIG welding: torch, arc, weld pool, filler rod and bead',small=1400)}
<svg class="spots" viewBox="0 0 2400 1300" aria-hidden="true">{''.join(spot(n+1,*x) for n,x in enumerate(SPOTS))}</svg></div>
<div class="tell">{t('ti','Saldatura TIG','TIG welding','h2')}
{t('tip','L’arco nasce tra un elettrodo di tungsteno e il pezzo. Un flusso di argon protegge il metallo fuso dall’aria, così il cordone resta compatto e pulito.','The arc forms between a tungsten electrode and the workpiece. A flow of argon protects the molten metal from the air, so the bead stays sound and clean.','p',' class="lead"')}</div>
{notes('tg',TIG,'parts')}
</section>
<section class="band light pieces">
{t('pz','Lamiere, tubi e telai','Sheet metal, pipes and frames','h2')}
<ul>{''.join(f'<li>{pic("s-"+k,1400,1050,"(max-width:760px) 100vw, 32vw","a-"+k,x,y,small=700)}{t("z-"+k,a,c,"h3")}{t("z-"+k+"-p",b,d,"p")}</li>' for k,a,b,c,d,x,y in PIECES)}</ul>
</section>
<section class="dark orbital" id="orbitale">
{pic('s-orb',1280,1600,'(max-width:760px) 100vw, 46vw','a-orb','Testa di saldatura orbitale chiusa intorno a un tubo in acciaio inox','Orbital welding head closed around a stainless steel tube',small=800,cls='view')}
<div class="tell">{t('or','Orbitale, quando il tubo si ripete','Orbital, when the tube repeats','h2')}
{t('orp','Una testa chiusa blocca il tubo e fa girare l’elettrodo intorno al giunto. Corrente e velocità seguono un programma, quindi ogni cordone è uguale al precedente.','A closed head clamps the tube and turns the electrode around the joint. Current and speed follow a program, so every bead matches the one before.','p',' class="lead"')}</div>
<div class="turn" role="img" {alt('a-turn','La testa orbitale aperta, vista di fronte: l’anello porta l’elettrodo intorno al tubo e il cordone si chiude','The orbital head opened, seen from the front: the ring carries the electrode around the tube and the bead closes','aria-label')}>
{pic('o-body',1400,1400,'(max-width:760px) 100vw, 44vw',small=700)}{pic('o-bead',1400,1400,'(max-width:760px) 100vw, 44vw',small=700,cls='o-bead')}{pic('o-rot',1400,1400,'(max-width:760px) 100vw, 44vw',small=700,cls='o-rot')}
<svg class="spots" viewBox="0 0 1400 1400" aria-hidden="true">{''.join(spot(*x) for x in RING)}</svg><i></i><b>3</b></div>
{notes('ob',ORB,'parts')}
</section>
<section class="band light finish" id="finitura">
<div class="tell">{t('fi','Finitura','Finishing','h2')}
{t('fip','Il calore lascia ossidi e aloni intorno al cordone. La finitura li toglie e dà alla superficie l’aspetto e la pulibilità richiesti.','Heat leaves oxides and stains around the bead. Finishing removes them and gives the surface the look and cleanability it needs.','p',' class="lead"')}</div>
<div class="tube" role="img" {alt('a-fin','Un tubo con tre saldature: prima con gli aloni del calore, poi satinato, decapato e sabbiato','A pipe with three welds: first with heat stains, then satin finished, pickled and sandblasted','aria-label')}>{LAY('f-raw','')}{''.join(LAY('f-'+x[0],'f-'+x[0]) for x in FINISH)}</div>
<ul>{''.join(f'<li>{pic("m-"+k,1200,924,"(max-width:760px) 100vw, 32vw","a-m-"+k,"Superficie da vicino: "+a.lower(),"Surface close-up: "+c.lower(),small=600)}{t("f-"+k,a,c,"h3")}{t("f-"+k+"-p",b,d,"p")}{t("f-"+k+"-u",u,v,"p"," class=use")}</li>' for k,a,b,u,c,d,v in FINISH)}</ul>
</section>
<section class="band mid also">
{t('al','Lavorazione e costruzione','Machining and construction','h2')}
<ul>{''.join(f'<li id="{x[0]}"><img loading="lazy" src="img/{x[1]}" {alt("a-"+x[0],*PIC[x[0]])}>{t("v-"+x[0],x[2],x[3],"h3")}{t("v-"+x[0]+"-p",x[4],x[5],"p")}</li>' for x in do if x[0]!='saldatura')}</ul>
</section>
"""
p=h[:h.index('<main>')+6]+body+h[h.index('</main>'):]
p=p.replace('<title>GTmec: dal disegno all’impianto</title>','<title>GTmec: i servizi</title>').replace('href="#azienda">Vai','href="#preparazione">Vai')
p=re.sub(r'(name="claude:search" content=")[^"]*',r'\1Services page of the GTmec website, in Italian and English: the journey of one welded joint. Preparation, argon purging inside pipes, manual TIG welding of sheet metal, pipes and frames, orbital TIG welding, then satin finish, chemical pickling and sandblasting. The scroll closes the pipe, fills it with argon and welds it.',p)
write('servizi.html',p,'GTmec: services')

if PROJECTS:
    body=f'''<section class="intro">
{t('ga','Progetti','Projects','h1')}
{t('gap','Impianti, componenti e strutture in acciaio','Steel plants, components and frames','p')}
</section>
<section class="band light wall" id="galleria">
<ul>{''.join(f'<li><img loading="lazy" src="img/{f}" alt="{nm}"><div class="fact"><strong>{nm}</strong>{t(f"ps{n}",x,y)}</div></li>' for n,(f,nm,x,y) in enumerate(PROJECTS))}</ul>
</section>
'''
    p=h[:h.index('<main>')+6]+body+h[h.index('</main>'):]
    p=p.replace('<title>GTmec: dal disegno all’impianto</title>','<title>GTmec: i progetti</title>').replace('href="#azienda">Vai','href="#galleria">Vai')
    p=re.sub(r'(name="claude:search" content=")[^"]*',r'\1Project gallery of the GTmec website, in Italian and English: photos of plants, components and weld details, each with its name, sector and year.',p)
    write('galleria.html',p,'GTmec: projects')
elif os.path.exists('galleria.html'): os.remove('galleria.html')

# the plan of the streets around the workshop and the weld that leads there; the drawings and plan.json come from plan_img.py
def plan(n,a):
    x0,y0,x1,y1=a['box'];x,y=a['end']
    return f'''<svg class="plan on-{n}" viewBox="0 0 {a['w']} {a['h']}" aria-hidden="true">
<image href="{stamp(f'img/plan-{n}.svg')}" x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}"/>
{''.join(f'<text transform="translate({u} {v}) rotate({r})" text-anchor="{k}" font-size="{a["f"]}">{nm}</text>' for u,v,r,nm,k in a['names'])}
</svg>
<svg class="plan way on-{n}" viewBox="0 0 {a['w']} {a['ih']}" aria-hidden="true">
<defs><mask id="m-{n}" maskUnits="userSpaceOnUse" x="0" y="-40" width="{a['w']}" height="{a['ih']+40}"><path class="run" pathLength="1" d="{a['d']}" stroke-width="{a['bead']+8}"/></mask><radialGradient id="g-{n}"><stop offset="0" stop-color="#fff"/><stop offset=".12" stop-color="#cfe6ff"/><stop offset=".4" stop-color="#78b9ff" stop-opacity=".45"/><stop offset="1" stop-color="#78b9ff" stop-opacity="0"/></radialGradient></defs>
<g mask="url(#m-{n})"><path class="edge" d="{a['d']}" stroke-width="{a['bead']+7}"/><image href="{stamp(f'img/way-{n}.webp')}" width="{a['w']}" height="{a['ih']}"/></g>
<path class="shop" d="{a['shop']}"/><text class="us" x="{a['name'][0]}" y="{a['name'][1]}" font-size="{a['f']*1.25:.0f}">GTmec</text>
<circle class="tip" r="{a['bead']*3.5:.0f}" fill="url(#g-{n})" transform="translate({x} {y})"/>
</svg>'''
PLAN=json.load(open('plan.json'))
body=f'''<section class="where" id="recapiti">
<div class="spot">
{chr(10).join(plan(*x) for x in PLAN.items())}
{t('co','Contatti','Contact','h1')}
<div class="card"><div class="logo" role="img" aria-label="GTmec"><b>GT<small>MEC.</small></b></div>
{INFO}
<a class="btn" href="{WAY}" target="_blank" rel="noopener">{t('way','Apri il percorso','Get directions','span')}<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M3 16h25M19 7l9 9-9 9"/></svg></a></div>
<p class="data">{t('data','Dati mappa','Map data')} © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>, <a href="https://overturemaps.org">Overture Maps</a></p>
</div>
</section>
'''
p=h[:h.index('<main>')+6]+body+h[h.index('</main>'):]
p=p.replace('<title>GTmec: dal disegno all’impianto</title>','<title>GTmec: i contatti</title>').replace('href="#azienda">Vai','href="#recapiti">Vai')
p=re.sub(r'(name="claude:search" content=")[^"]*',r'\1Contact page of the GTmec website, in Italian and English: how to reach the company with a plan of the streets around the workshop in Via Visconti Venosta 95, Bandito (CN), and a link to directions.',p)
write('contatti.html',p,'GTmec: contact')
