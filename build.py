# writes index.html from one list of texts, so Italian and English stay in step
import hashlib,json,os,re
# the address of the style and script changes with their content, so a browser never mixes an old copy with a new page
STAMP=True
stamp=lambda f:f+'?v='+hashlib.sha256(open(f,'rb').read()).hexdigest()[:8] if STAMP else f
# company data: leave '' until it is known. What is empty does not appear on the site.
COMPANY=dict(tel='',mail='',address='',vat='',privacy='')  # privacy: address of the privacy page
# projects: (image, name, sector and year in Italian, in English). While the list is empty, the Projects pages and links are hidden.
PROJECTS=[]
# True lets search engines list the site
PUBLIC=False
T={}
# company facts under the opening: label, fact, one line of explanation
FACTS=[('years',('Esperienza','Experience'),('Dal 2007','Since 2007'),('Attività continuativa nella costruzione metalmeccanica e impiantistica, con sistema di qualità certificato ISO 9001','Continuous work in metal and plant construction, with an ISO 9001 certified quality system')),
('work',('Lavorazioni','Processes'),('Saldatura e meccanica','Welding and machining'),('Saldature di precisione e lavorazioni meccaniche fedeli al disegno','Precision welding and machining, true to the drawing')),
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
SEAM=[('wide',1440,4180,'M800.0 -10.0C800.0 9.9 800.0 19.9 800.0 33.1C800.0 392.8 622.2 430.3 548.0 790.0C522.0 916.0 522.0 1042.0 548.0 1168.0C605.1 1444.7 834.9 1413.3 892.0 1690.0C918.0 1816.0 918.0 1942.0 892.0 2068.0C834.9 2344.7 605.1 2313.3 548.0 2590.0C522.0 2716.0 522.0 2842.0 548.0 2968.0C605.1 3244.7 834.9 3213.3 892.0 3490.0C918.0 3616.0 918.0 3742.0 892.0 3868.0C865.4 3996.8 832.0 4061.2 832.0 4190.0'),
('phone',390,3190,'M355.0 -10.0C355.0 51.9 355.0 103.8 355.0 173.0C355.0 348.8 44.6 374.2 35.0 550.0C27.2 693.3 27.2 836.7 35.0 980.0C42.4 1115.2 347.6 1104.8 355.0 1240.0C362.8 1383.3 362.8 1526.7 355.0 1670.0C347.6 1805.2 42.4 1794.8 35.0 1930.0C27.2 2073.3 27.2 2216.7 35.0 2360.0C42.4 2495.2 347.6 2484.8 355.0 2620.0C362.8 2763.3 362.8 2906.7 355.0 3050.0C351.7 3110.0 349.0 3140.0 349.0 3200.0')]
# what each sector asks of a weld. Keep only what the workshop really does and checks
NEED={'alimentare':('Saldature sanitarie a piena penetrazione, assenza di zone morte e pulibilità CIP','Full-penetration sanitary welds, zero dead legs and CIP cleanability'),
'farmaceutico':('Saldature con flussaggio inerte, <span class="nb">micro-rugosità</span> controllata (Ra) e passivazione','Inert-gas purged welds, controlled <span class="nb">micro-roughness</span> (Ra) and passivation'),
'energetico':('Resistenza a fatica termica, cicli di pressione e sollecitazioni strutturali continue','Resistance to thermal fatigue, pressure cycling and continuous structural loads'),
'acque':('Tenuta alla corrosione interstiziale, ai cloruri e agli agenti chimici aggressivi','Resistance to crevice corrosion, chlorides and aggressive chemical agents')}
facts='\n'.join(f'<div><dt>0{n} / {t("f-"+k,*l)}</dt>{t("f-"+k+"-d",*d,"dd",' class="val"')}{t("f-"+k+"-p",*p,"dd")}</div>' for n,(k,l,d,p) in enumerate(FACTS,1))
ANG=(-43,-14,14,43)
on=lambda n:' on' if n==0 else ''
NAMES=''.join(f'<li class="on-arc{on(n)}" style="--a:{ANG[n]}deg" data-a="{ANG[n]}"><i></i><a href="settori.html#{x[0]}" aria-describedby="say-{x[0]}">{t(x[0],x[1],x[2])}</a></li>' for n,x in enumerate(sec))
SAY=''.join(f'<div class="say{on(n)}">'+t(x[0]+'-p',*NEED[x[0]],'p',' id="say-'+x[0]+'"')+f'<a class="link" href="settori.html#{x[0]}">'+t('go-'+x[0],x[5],x[6])+'</a></div>' for n,x in enumerate(sec))
# service: id, picture, name, sentence, detail label, detail
do=[('lavorazione','mech.webp','Lavorazione e finitura','Machining and finishing','Componenti meccanici in inox, alluminio, ghisa e ferro','Mechanical components in stainless steel, aluminium, cast iron and carbon steel',('Materiali','Materials'),('Acciaio inox, alluminio, ghisa, ferro','Stainless steel, aluminium, cast iron, carbon steel')),
('saldatura','weld.webp','Saldatura TIG','TIG welding','Su acciaio inox, alluminio e ghisa','On stainless steel, aluminium and cast iron',('Materiali','Materials'),('Acciaio inox, alluminio, ghisa','Stainless steel, aluminium, cast iron')),
('costruzione','tank3.webp','Costruzione','Construction','Dal disegno alla messa in opera','From drawing to installation',('Costruiamo','We build'),('Componenti, strutture e tubazioni','Components, frames and pipework'))]
PIC={'lavorazione':('Flange lavorate in acciaio inox','Machined stainless steel flanges'),'saldatura':('Primo piano di un cordone di saldatura TIG su acciaio inox','Close-up of a TIG weld bead on stainless steel'),'costruzione':('Serbatoio, pompe e tubazioni in acciaio inox','Stainless steel tank, pumps and pipework')}
INFO=''.join(f"<div>{t('c'+k,x,y,'dt')}<dd>{v}</dd></div>" for k,x,y,v in(
 ('tel','Telefono','Phone',COMPANY['tel'] and f'<a href="tel:{re.sub(r"[^+0-9]","",COMPANY["tel"])}">{COMPANY["tel"]}</a>'),
 ('mail','Email','Email',COMPANY['mail'] and f'<a href="mailto:{COMPANY["mail"]}">{COMPANY["mail"]}</a>'),
 ('adr','Sede','Address',COMPANY['address'])) if v)
INFO=f'<dl>{INFO}</dl>' if INFO else t('soon','Recapiti in aggiornamento','Contact details coming soon','p',' class="soon"')
ROBOTS='' if PUBLIC else '\n<meta name="robots" content="noindex">'
QUOTE=('Richiedete un preventivo','Request a quote')
END=f"""<section class="band light end">
{t('talk','Parliamo del vostro impianto','Let’s talk about your plant','h2')}
{t('send',*QUOTE,'a',' class="btn" href="contatti.html"')}
</section>
"""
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
<meta name="description" content="Lavorazione dell’acciaio inox, saldature TIG e componenti su disegno per l’industria. Azienda certificata ISO 9001.">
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
{t('sec','Dove la saldatura conta','Where welding matters','h2')}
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
{t('allc','Tutti i contatti','All contact details','a',' class="link" href="contatti.html"') if '<dl>' in INFO else t('allc','Come chiedere un preventivo','How to request a quote','a',' class="link" href="contatti.html"')}</div>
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
<div class="open">{t('st','Settori','Sectors','h1')}{t('stp','Costruiamo componenti, strutture e tubazioni per quattro industrie in cui la saldatura conta','We build components, frames and pipework for four industries where welding matters','p',' class="lead"')}</div>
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
body+=END
i=h.index('<main>')+6;j=h.index('</main>')
p=h[:i]+body+h[j:]
p=p.replace('<title>GTmec: dal disegno all’impianto</title>','<title>GTmec: i settori</title>').replace('href="#azienda">Vai','href="#alimentare">Vai')
p=re.sub(r'(name="claude:search" content=")[^"]*',r'\1Sectors page of the GTmec website, in Italian and English. Four industries: food, pharmaceutical, energy and water treatment, each with a large welded steel component. One TIG weld runs down the page with the scroll and joins them.',p)
write('settori.html',p,'GTmec: sectors')

body=f'''<section class="intro">
{t('sv','Servizi','Services','h1')}
{t('svp','Un solo fornitore, dal componente finito all’impianto in opera','One supplier, from the finished component to the installed plant','p')}
{'<nav aria-label="Servizi / Services">'+''.join(t('h-'+x[0],x[2],x[3],'a',f' href="#{x[0]}"') for x in do)+'</nav>'}
</section>
'''
for n,x in enumerate(do):
    body+=f'''<section class="band {('light','dark','mid')[n]} sector" id="{x[0]}">
<div>{t('v-'+x[0],x[2],x[3],'h2')}{t('v-'+x[0]+'-p',x[4],x[5],'p',' class="lead"')}
<dl><div>{t('w-'+x[0],*x[6],'dt')}{t('w-'+x[0]+'-d',*x[7],'dd')}</div></dl></div>
<img class="shot" loading="lazy" src="img/{x[1]}" {alt('a-'+x[0],*PIC[x[0]])}>
</section>
'''
body+=END
p=h[:h.index('<main>')+6]+body+h[h.index('</main>'):]
p=p.replace('<title>GTmec: dal disegno all’impianto</title>','<title>GTmec: i servizi</title>').replace('href="#azienda">Vai','href="#lavorazione">Vai')
p=re.sub(r'(name="claude:search" content=")[^"]*',r'\1Services page of the GTmec website, in Italian and English: machining and finishing of mechanical components, TIG welding, construction from drawing to installation. Each service has a large steel photo and its materials.',p)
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

body=f'''<section class="intro">
{t('co','Contatti','Contact','h1')}
{t('cop','Raccontateci che cosa vi serve','Tell us what you need','p')}
</section>
<section class="band light reach" id="recapiti">
{INFO}
<div>{t('pre','Per un preventivo','For a quote','h2')}{t('prep',*(('Indicate il materiale, la quantità e i tempi. Se avete un disegno, allegatelo all’email.','Tell us the material, the quantity and when you need it. If you have a drawing, attach it to the email.') if COMPANY['mail'] else ('Indicate il materiale, la quantità e i tempi','Tell us the material, the quantity and when you need it')),'p')}</div>
</section>
'''
p=h[:h.index('<main>')+6]+body+h[h.index('</main>'):]
p=p.replace('<title>GTmec: dal disegno all’impianto</title>','<title>GTmec: i contatti</title>').replace('href="#azienda">Vai','href="#recapiti">Vai')
p=re.sub(r'(name="claude:search" content=")[^"]*',r'\1Contact page of the GTmec website, in Italian and English: how to reach the company and what to send for a quote.',p)
write('contatti.html',p,'GTmec: contact')
