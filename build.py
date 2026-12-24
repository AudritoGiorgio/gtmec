# writes index.html from one list of texts, so Italian and English stay in step
import json,re
T={}
def t(k,it,en,tag='',a=''):
    T[k]=en;return f'<{tag} data-t="{k}"{a}>{it}</{tag}>' if tag else f'<span data-t="{k}">{it}</span>'
nav=[('azienda','Azienda','Company'),('settori','Settori','Sectors'),('servizi','Servizi','Services'),('progetti','Progetti','Projects'),('contatti','Contatti','Contact')]
URL=lambda i:'galleria.html' if i=='progetti' else f'{i}.html' if i in('settori','servizi','contatti') else f'index.html#{i}'
N=lambda p:''.join(t(p+i,a,b,'a',f' href="{URL(i)}"') for i,a,b in nav)
LOGO='<a class="logo" href="index.html" aria-label="GTmec"><b>GT<small>MEC.</small></b></a>'
S=[('Il vostro disegno','Your drawing'),('Telai e linea principale','Frames and main line'),('Serbatoi e pompe','Tanks and pumps'),('Moduli filtranti','Filter modules'),('Collegamenti: impianto finito','Connections: finished plant')]
pics=''.join(f'<div{" class=on" if n==2 else ""}>'+''.join(f'<img {"src" if n==2 else "data-src"}="img/{f}" alt="">' for f in([f'w{n}.webp',f'w{n}L.svg'] if n<4 else ['w4.webp']))+'</div>' for n in range(5))
TODO=lambda k:t(k,'da inserire','to be added','span',' class="todo"')
# sector: id, name, sentence, what we build, materials, parts (image, x %, y %, width %, depth, label)
sec=[
('alimentare','Alimentare','Food','Dove l’igiene viene prima di tutto.','Where hygiene comes first.','Acciaio inox','Stainless steel',
 [('tank',45,42,58,26,'Serbatoi','Tanks'),('hopper',82,66,36,52,'Tramogge','Hoppers'),('elbow',17,76,32,78,'Curve saldate','Welded elbows')]),
('farmaceutico','Farmaceutico','Pharmaceutical','Dove ogni giunto deve tenere.','Where every joint must hold.','Acciaio inox','Stainless steel',
 [('housing',50,42,56,26,'Contenitori filtro','Filter housings'),('spool',20,72,40,56,'Tubazioni','Pipework'),('tee',82,70,34,80,'Raccordi','Fittings')]),
('energetico','Energetico','Energy','Dove gli impianti non si fermano.','Where plants never stop.','Acciaio inox, ferro','Stainless steel, carbon steel',
 [('flanged',47,40,52,26,'Componenti flangiati','Flanged components'),('manifold',66,79,56,56,'Collettori','Manifolds'),('flange',17,70,30,82,'Flange','Flanges')]),
('acque','Trattamento acque','Water treatment','Dove l’acqua si filtra e si depura.','Where water is filtered and purified.','Acciaio inox','Stainless steel',
 [('rack',47,40,62,26,'Moduli','Modules'),('filter',84,58,42,54,'Filtri','Filters'),('gaugepipe',24,80,40,80,'Tubazioni','Pipework')])]
def parts(k,ps,lazy=''):
    return ''.join(f'<span class="part" style="--x:{x}%;--y:{y}%;--w:{w}%;--d:{d};--i:{n}"><img src="img/p-{f}.webp" width="900" height="900" alt=""{lazy}>{t(f"{k}-{n}",i,e)}</span>' for n,(f,x,y,w,d,i,e) in enumerate(ps))
ANG=(-43,-14,14,43)
on=lambda n:' on' if n==0 else ''
NAMES=''.join(f'<li class="on-arc{on(n)}" style="--a:{ANG[n]}deg" data-a="{ANG[n]}"><i></i><a href="settori.html#{x[0]}" aria-describedby="say-{x[0]}">{t(x[0],x[1],x[2])}</a></li>' for n,x in enumerate(sec))
SAY=''.join(f'<div class="say{on(n)}">'+t(x[0]+'-p',x[3],x[4],'p',' id="say-'+x[0]+'"')+f'<a class="link" href="settori.html#{x[0]}">'+t('gosec','Scopri il settore','Explore the sector')+'</a></div>' for n,x in enumerate(sec))
# service: id, picture, name, sentence, detail label, detail
do=[('lavorazione','mech.webp','Lavorazione e finitura','Machining and finishing','Componenti meccanici in inox, alluminio, ghisa e ferro.','Mechanical components in stainless steel, aluminium, cast iron and carbon steel.',('Materiali','Materials'),('Acciaio inox, alluminio, ghisa, ferro','Stainless steel, aluminium, cast iron, carbon steel')),
('saldatura','weld.webp','Saldatura TIG','TIG welding','Su acciaio inox, alluminio e ghisa.','On stainless steel, aluminium and cast iron.',('Materiali','Materials'),('Acciaio inox, alluminio, ghisa','Stainless steel, aluminium, cast iron')),
('costruzione','tank.webp','Costruzione','Construction','Dal disegno alla messa in opera.','From drawing to installation.',('Costruiamo','We build'),('Componenti, strutture e tubazioni','Components, frames and pipework'))]
FACT=lambda:t('pn','Nome del progetto','Project name','strong',' class="todo"')+t('ps','Settore e anno da inserire','Sector and year to be added','span')
INFO=lambda:''.join(f"<div>{t('c'+k,x,y,'dt')}<dd>{TODO('td'+n)}</dd></div>" for k,x,y,n in(('tel','Telefono','Phone','3'),('mail','Email','Email','2'),('adr','Sede','Address','4')))
h=f'''<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<title>GTmec: dal disegno all’impianto</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="Lavorazione dell’acciaio inox, saldature TIG e componenti su disegno per l’industria. Azienda certificata ISO 9001.">
<meta name="theme-color" content="#0a1420">
<link rel="preload" href="fonts/hanken-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css">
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
<h1>{t('slogan','Dal disegno<br>all’impianto','From drawing<br>to plant')}</h1>
{t('sub','Componenti, strutture e tubazioni in acciaio inox per l’industria.','Stainless steel components, frames and pipework for industry.','p',' class="sub"')}
<div class="pic" role="img" aria-label="Un impianto con serbatoi, pompe e tubazioni in acciaio inox che passa dal disegno al metallo">{pics}</div>
<div class="steps">
{t('send','Contattateci','Contact us','a',' class="btn" href="#contatti"')}
<p aria-live="polite"><strong id="lab">Passo 2 di 4.</strong> <span id="txt">{S[2][0]}</span></p>
<div class="row" id="row" role="group" aria-label="Passi della costruzione">{''.join(f'<button type="button" aria-label="{a}" aria-pressed="{"true" if n==2 else "false"}"{" class=done" if n<=2 else ""}>{t("draw","Disegno","Drawing") if n==0 else n}</button>' for n,(a,b) in enumerate(S))}</div>
</div>
</section>

<section class="band light who" id="azienda">
{t('who','Ogni saldatura porta la nostra firma.','Every weld carries our signature.','h2')}
{t('whop','Dal 2007 lavoriamo inox, alluminio, ghisa e ferro. Il nostro sistema di qualità è certificato ISO 9001.','Since 2007 we have worked stainless steel, aluminium, cast iron and carbon steel. Our quality system is ISO 9001 certified.','p')}
</section>

<section class="band sectors" id="settori" style="--at:-43">
<div class="pipe" aria-hidden="true"><img src="img/pipe.webp" width="1800" height="1800" alt="" loading="lazy"></div>
<div class="talk">
{t('sec','Dove la saldatura conta.','Where welding matters.','h2')}
<div class="says">{SAY}</div>
</div>
<ul>{NAMES}</ul>
<b class="mark" aria-hidden="true"></b>
</section>

<section class="band light services" id="servizi">
{t('do','Servizi','Services','h2')}
<ul>{''.join(f'<li class="svc{" on" if n==1 else ""}"><a href="servizi.html#{x[0]}"><span class="cut"><img loading="lazy" src="img/{x[1]}" alt=""></span><span class="cap"><strong>{t("v-"+x[0],x[2],x[3])}</strong>{t("v-"+x[0]+"-p",x[4],x[5])}</span></a></li>' for n,x in enumerate(do))}</ul>
</section>

<section class="band mid work" id="progetti">
<div class="far"><img loading="lazy" src="img/water.webp" alt="Impianto di filtrazione in acciaio inox: serbatoi, moduli e tubazioni"></div>
<div class="near"><img loading="lazy" src="img/detail.webp" alt="Primo piano di una saldatura TIG su una curva di tubo in acciaio inox"></div>
<div class="head">{t('prj','Progetti','Projects','h2')}{t('prjp','L’impianto e il suo dettaglio.','The plant and its detail.','p')}</div>
<div class="fact">{FACT()}</div>
{t('gal','Vai alla galleria','Go to the gallery','a',' class="link" href="galleria.html"')}
</section>

<section class="band dark visit" id="contatti">
<img class="back" loading="lazy" src="img/pipes.webp" alt="">
{t('con','Contatti','Contact','h2',' class="sr"')}
<div class="card"><div class="logo" role="img" aria-label="GTmec"><b>GT<small>MEC.</small></b></div>
<dl>{INFO()}</dl>
{t('allc','Tutti i contatti','All contact details','a',' class="link" href="contatti.html"')}</div>
<nav aria-label="Scoprite il sito / Explore the site">{''.join(f'<a href="{URL(k)}">{t("x-"+k,x,y)}<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M3 16h25M19 7l9 9-9 9"/></svg></a>' for k,x,y in nav if k!='contatti')}</nav>
</section>
</main>
<footer>
<div>{LOGO}</div>
<nav aria-label="Piè di pagina">{N('b-')}</nav>
<p><span>GTmec</span><span>{t('vat','Partita IVA:','VAT number:')} {TODO('td5')}</span><span>{t('priv','Informativa privacy:','Privacy policy:')} {TODO('td6')}</span>{t('ill','Immagini 3D illustrative','Illustrative 3D images','span')}</p>
</footer>
<script id="en" type="application/json">EN_JSON</script>
<script src="script.js"></script>
</body>
</html>
'''
T['steps']=[[a for a,b in S],[b for a,b in S]]
def write(name,html,title_en):
    keys=set(re.findall(r'data-t="([^"]+)"',html))
    D={k:v for k,v in T.items() if k in keys or k=='steps'};D['title']=title_en
    open(name,'w').write(html.replace('EN_JSON',json.dumps(D,ensure_ascii=False).replace('</','<\\/')))
write('index.html',h,'GTmec: from drawing to plant')
body=f'''<section class="intro">
{t('st','Settori','Sectors','h1')}
{t('stp','Costruiamo componenti, strutture e tubazioni per quattro industrie in cui la saldatura conta.','We build components, frames and pipework for four industries where welding matters.','p')}
{'<nav aria-label="Settori / Sectors">'+''.join(t('g-'+x[0],x[1],x[2],'a',f' href="#{x[0]}"') for x in sec)+'</nav>'}
</section>
'''
for n,(k,a,b,c,d,m1,m2,ps) in enumerate(sec):
    body+=f'''<section class="band {('light','dark','mid','dark')[n]} sector" id="{k}">
<div>{t(k,a,b,'h2')}{t(k+'-p',c,d,'p',' class="lead"')}
<dl><div>{t('wb','Costruiamo','We build','dt')}<dd>{'<br>'.join(t(f'{k}-{i}',p[5],p[6]) for i,p in enumerate(ps))}</dd></div><div>{t('wm','Materiali','Materials','dt')}{t(k+'-m',m1,m2,'dd')}</div></dl>
{t('send','Contattateci','Contact us','a',' class="btn" href="contatti.html"')}</div>
<div class="parts on" aria-hidden="true">{parts(k,ps,' loading="lazy"')}</div>
</section>
'''
i=h.index('<main>')+6;j=h.index('</main>')
p=h[:i]+body+h[j:]
p=p.replace('<title>GTmec: dal disegno all’impianto</title>','<title>GTmec: i settori</title>').replace('href="#azienda">Vai','href="#alimentare">Vai')
p=re.sub(r'(name="claude:search" content=")[^"]*',r'\1Sectors page of the GTmec website, in Italian and English. Four industries: food, pharmaceutical, energy and water treatment, each with what is built, the materials and brushed steel parts that follow the pointer. A menu at the top jumps to each sector.',p)
write('settori.html',p,'GTmec: sectors')

body=f'''<section class="intro">
{t('sv','Servizi','Services','h1')}
{t('svp','Un solo fornitore, dal componente finito all’impianto in opera.','One supplier, from the finished component to the installed plant.','p')}
{'<nav aria-label="Servizi / Services">'+''.join(t('h-'+x[0],x[2],x[3],'a',f' href="#{x[0]}"') for x in do)+'</nav>'}
</section>
'''
for n,x in enumerate(do):
    body+=f'''<section class="band {('light','dark','mid')[n]} sector" id="{x[0]}">
<div>{t('v-'+x[0],x[2],x[3],'h2')}{t('v-'+x[0]+'-p',x[4],x[5],'p',' class="lead"')}
<dl><div>{t('w-'+x[0],*x[6],'dt')}{t('w-'+x[0]+'-d',*x[7],'dd')}</div></dl>
{t('send','Contattateci','Contact us','a',' class="btn" href="contatti.html"')}</div>
<img class="shot" loading="lazy" src="img/{x[1]}" alt="">
</section>
'''
p=h[:h.index('<main>')+6]+body+h[h.index('</main>'):]
p=p.replace('<title>GTmec: dal disegno all’impianto</title>','<title>GTmec: i servizi</title>').replace('href="#azienda">Vai','href="#lavorazione">Vai')
p=re.sub(r'(name="claude:search" content=")[^"]*',r'\1Services page of the GTmec website, in Italian and English: machining and finishing of mechanical components, TIG welding, construction from drawing to installation. Each service has a large steel photo and its materials.',p)
write('servizi.html',p,'GTmec: services')

body=f'''<section class="intro">
{t('ga','Progetti','Projects','h1')}
{t('gap','Impianti, componenti e strutture in acciaio.','Steel plants, components and frames.','p')}
</section>
<section class="band light wall" id="galleria">
<ul>{''.join(f'<li><img loading="lazy" src="img/{f}.webp" alt=""><div class="fact">{FACT()}</div></li>' for f in('w4','part','detail','pipes','filt','tank'))}</ul>
{t('gan','Immagini 3D illustrative, in attesa delle foto dei progetti.','Illustrative 3D images, until the project photos are added.','p')}
</section>
'''
p=h[:h.index('<main>')+6]+body+h[h.index('</main>'):]
p=p.replace('<title>GTmec: dal disegno all’impianto</title>','<title>GTmec: i progetti</title>').replace('href="#azienda">Vai','href="#galleria">Vai')
p=re.sub(r'(name="claude:search" content=")[^"]*',r'\1Project gallery of the GTmec website, in Italian and English: six large steel images of plants, components and weld details, with project names still to be added.',p)
write('galleria.html',p,'GTmec: projects')

body=f'''<section class="intro">
{t('co','Contatti','Contact','h1')}
{t('cop','Raccontateci che cosa vi serve. Vi risponde l’ufficio tecnico.','Tell us what you need. Our technical office will answer.','p')}
</section>
<section class="band light reach" id="recapiti">
<dl>{INFO()}</dl>
<div>{t('pre','Per un preventivo','For a quote','h2')}{t('prep','Indicate il materiale, la quantità e i tempi. Se avete un disegno, allegatelo all’email.','Tell us the material, the quantity and when you need it. If you have a drawing, attach it to the email.','p')}</div>
</section>
'''
p=h[:h.index('<main>')+6]+body+h[h.index('</main>'):]
p=p.replace('<title>GTmec: dal disegno all’impianto</title>','<title>GTmec: i contatti</title>').replace('href="#azienda">Vai','href="#recapiti">Vai')
p=re.sub(r'(name="claude:search" content=")[^"]*',r'\1Contact page of the GTmec website, in Italian and English: phone, email and address (still to be added) and what to send for a quote.',p)
write('contatti.html',p,'GTmec: contact')
