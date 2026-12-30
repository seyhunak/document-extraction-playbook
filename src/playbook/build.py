"""Builds build/playbook.html, which render.js prints to PDF. Run from the repo root."""
import html, json, math, os, re, sys
sys.path.insert(0,'src/example'); sys.dont_write_bytecode=True
import extract_check as x
INK,MUT,LINE,SOFT='#141a26','#566072','#d5dae3','#f2f4f8'
AG,HU='#0b5563','#e8590c'; AGS,HUS='#e2f0f3','#fdeadf'; S1,S2='#a3adbd','#2f3a4f'

def fo(x,y,w,h,t,cls=''):
    return f'<foreignObject x="{x}" y="{y}" width="{w}" height="{h}"><div xmlns="http://www.w3.org/1999/xhtml" class="fo {cls}" style="height:{h}px"><span>{t}</span></div></foreignObject>'
def box(x,y,w,h,t,fill,stroke,cls=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>'+fo(x+5,y+2,w-10,h-4,t,cls)
def tx(x,y,t,a='start',s=11.5,f=INK,w=400): return f'<text x="{x}" y="{y}" text-anchor="{a}" font-size="{s}" fill="{f}" font-weight="{w}">{t}</text>'
def ln(x1,y1,x2,y2,c=MUT,w=1.4): return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" marker-end="url(#a)"/>'
def path(d,c=MUT,w=1.4): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" marker-end="url(#a)"/>'
def dia(x,y,r,f=HU,t=''): return f'<path d="M{x} {y-r}L{x+r} {y}L{x} {y+r}L{x-r} {y}Z" fill="{f}"/>'+(tx(x,y+4,t,'middle',11,'#fff',700) if t else '')
DEFS=f'<defs><marker id="a" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L8 4L0 8Z" fill="{MUT}"/></marker></defs>'
def svg(h,c,label,w=674): return f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{html.escape(label)}">{DEFS}{c}</svg>'
def fig(title,s,cap=''): return f'<figure><figcaption class="ft">{title}</figcaption>{s}'+(f'<div class="cap">{cap}</div>' if cap else '')+'</figure>'
def bar(x,y,w,h,f):
    r=min(4,w/2); return f'<path d="M{x} {y}H{x+w-r}Q{x+w} {y} {x+w} {y+r}V{y+h-r}Q{x+w} {y+h} {x+w-r} {y+h}H{x}Z" fill="{f}"/>'
def table(head,rows,widths,cls=''):
    c=''.join(f'<col style="width:{w}%">' for w in widths)
    o=f'<table class="{cls}"><colgroup>{c}</colgroup><thead><tr>'+''.join(f'<th scope="col">{h}</th>' for h in head)+'</tr></thead><tbody>'
    for r in rows: o+=f'<tr><th scope="row">{r[0]}</th>'+''.join(f'<td>{v}</td>' for v in r[1:])+'</tr>'
    return o+'</tbody></table>'
P=[]
def page(body,sec=''):
    n=len(P)+1
    P.append(f'<section class="page"><div class="body">{body}</div><footer><span>Document extraction playbook</span><span>{sec}</span><span>{n}</span></footer></section>')
def h1(i,t): return f'<h1 id="s{i}">{i}. {t}</h1>'
load=lambda f: json.load(open(f,encoding='utf-8'))
A=load('src/content/methods.json')
sup=lambda t: re.sub(r'\{([\d,]+)\}',r'<sup>\1</sup>',t)
STYLE={'q':(SOFT,'#b9c1ce',''),'p':('#fff',S1,''),'m':('#fff',INK,''),'r':(AGS,AG,''),'d':(HUS,HU,''),'s':(AG,AG,'w'),'a':(S2,S2,'w b')}
def diagram(a):
    """Draws the nodes and edges that the slide deck also uses."""
    s=''
    for X,y,w,h,k,t in a['nodes']:
        if k=='g': s+=f'<rect x="{X}" y="{y}" width="{w}" height="{h}" rx="7" fill="none" stroke="{S1}" stroke-width="1.2" stroke-dasharray="4 4"/>'
    for e in a['edges']:
        pts=e if not isinstance(e[-1],str) else e[:-1]
        d='M'+'L'.join(f'{x} {y}' for x,y in pts)
        s+=path(d).replace('/>',' marker-start="url(#a)"/>') if isinstance(e[-1],str) else path(d)
    for X,y,w,h,k,t in a['nodes']:
        if k!='g': f,st,c=STYLE[k]; s+=box(X,y,w,h,t,f,st,c)
    for x,y,t in a['labels']: s+=tx(x,y,t,s=12,f=MUT)
    return svg(a['h'],s,a['name']+': '+a['tag']+'. '+' '.join(a['how']))
def num(v,u,whole=False,dp=1): return (f'{v:.0f}' if whole else f'{v:.{dp}f}')+u
def chart(c,left=214,width=370):
    S=c['series']; two=len(S)>1; bh=11 if two else 17; gap=(len(S)*bh+9) if two else 25; dp=c.get('dp',1); wh=all(float(v).is_integer() for r in c['values'] for v in r)
    s=''; y=0; k=width/c['max']
    if two:
        for i,n in enumerate(S): s+=f'<rect x="{left+i*190}" y="0" width="11" height="11" rx="2" fill="{[S1,AG][i]}"/>'+tx(left+17+i*190,10,n,s=12)
        y=22
    y0=y
    for j,l in enumerate(c['labels']):
        s+=tx(left-10,y+(len(S)*bh)/2+4,l,'end',12.3)
        for i in range(len(S)):
            v=c['values'][i][j]; f=[S1,AG][i] if two else (AG if j in c['hi'] else S1); yy=y+i*(bh+1)
            s+=bar(left,yy,v*k,bh,f)+tx(left+v*k+7,yy+bh-1.5 if two else yy+13,num(v,c['unit'],wh,dp),w=700,s=11.4 if two else 11.8)
        y+=gap
    s+=f'<line x1="{left}" y1="{y0-3}" x2="{left}" y2="{y-6}" stroke="{MUT}"/>'
    return svg(y-4,s,c['title']+'. '+' '.join(f"{l}: "+', '.join(f'{n} {num(c["values"][i][j],c["unit"],wh,dp)}' for i,n in enumerate(S))+'.' for j,l in enumerate(c['labels'])))
def pseudo(L): return '<pre class="code">'+re.sub(r'(#.*)',r'<i>\1</i>',html.escape('\n'.join(L),quote=False))+'</pre>'
ul=lambda L: '<ul>'+''.join(f'<li>{t}</li>' for t in L)+'</ul>'
KEY='<div class="key wrap">'+''.join(f'<span><i style="background:{f};border:1.3px solid {s}"></i>{t}</span>' for f,s,t in [('#fff',INK,'An AI model'),('#fff',S1,'Ordinary code'),(HUS,HU,'A person decides'),(AGS,AG,'Rules and evidence')])+'</div>'
GROUPS=[('How do you read the page?','Pick one to start',[1,2,3]),('Is it long or mixed?','Make the job smaller',[4,5]),('Is it right?','Never skip this one',[6,7,8]),('What about the rest?','A few fields, not all',[9])]

# ---------- 1 cover: the nine diagrams, drawn small
W='#fff'; fnt='style="font-family:Archivo"'
s=''
for i,a in enumerate(A):
    k=.292; ox=60+i%3*238; oy=470+i//3*176; dy=(118-a['h']*k)/2
    g=''
    for e in a['edges']: g+='<path d="M'+'L'.join(f'{x} {y}' for x,y in e)+f'" fill="none" stroke="{W}" stroke-width="5"/>'
    for X,y,w,h,t,_ in a['nodes']:
        f=HU if t=='d' else W if t in 'ra' else AG
        g+=f'<rect x="{X}" y="{y}" width="{w}" height="{h}" rx="12" fill="{f}" stroke="{HU if t=="d" else W}" stroke-width="7"/>'
    s+=f'<g transform="translate({ox} {oy+dy:.1f}) scale({k})">{g}</g><text x="{ox}" y="{oy+138}" font-size="15" font-weight="600" fill="{W}" {fnt}>{a["n"]}. {a["name"]}</text>'
P.append(f"""<section class="page cover"><svg viewBox="0 0 794 1123" width="794" height="1123" aria-hidden="true">{s}</svg>
<div class="ct"><h1>The document<br>extraction<br>playbook</h1><p>Nine ways to turn documents into data you can trust, and how each one fails</p></div>
<div class="cb"><span><i class="d"></i>A person decides</span><span class="r">December 2026</span></div></section>""")

# ---------- 2 summary
assert [round(100*.99**n) for n in (12,65)]==[89,52]
toc=[('Start here',[('kinds','Four ways to be wrong',3),('map','Find your method',4)]),('The nine methods',[(f's{a["n"]}',f'{a["n"]}. {a["name"]}',4+a['n']) for a in A]),('Combine and run',[('side','Side by side',14),('list','Write the field list',15),('join','Put the methods together',16),('size','How good is good enough?',17),('ex','Which check catches what',18),('plan','Six weeks to one document type',19),('ck','Checklist',20),('src','Sources',21)])]
page(f"""<h1 class="plain">The short version</h1>
<p class="lead">Your system reads 99% of the fields correctly. That sounds finished. But if a document has 65 fields, only about half of your documents come out with every field right.</p>
<p>Reading documents looks like a solved problem in a demo. In daily work, the hard part is to know <b>which</b> field is wrong. This playbook covers nine methods for reading documents and checking the result, how each one fails, and how to combine them so that people look at a few fields and not at every page.</p>
<h2>Five rules</h2>
<ol class="rules">
<li><b>Count documents as well as fields.</b> One wrong field can spoil a payment or a contract.</li>
<li><b>Take the simplest reader that works.</b> If the text is already in the file, do not ask a model to look at a picture of it.</li>
<li><b>No quote, no value.</b> Every value comes with the words it was taken from, and code checks them.</li>
<li><b>Let the document check itself.</b> Sums, dates and checksums cost nothing.</li>
<li><b>Send people fields, not documents.</b> And always add a random sample of what passed.</li></ol>
<div class="two"><div><h2>Who this is for</h2><p>People who turn invoices, contracts, forms or claims into data: operations and finance leads, engineers, and risk teams.</p><h2>How to use it</h2><p>Start with the four errors on <a href="#kinds">page 3</a>. Each method then has one page with a diagram, pseudocode, evidence and common failures. <a href="#ex">Page 18</a> has a program that shows which check catches which error.</p>
<h2>How to read the diagrams</h2>{KEY}<p class="small">Orange marks a decision by a person.</p></div>
<nav class="tight">"""+''.join(f'<h2>{g}</h2>'+''.join(f'<a href="#{i}"><span>{t}</span><span>{p}</span></a>' for i,t,p in L) for g,L in toc)+'</nav></div>','Summary')

# ---------- 3 four errors
R=x.score(json.load(open('src/example/invoices.json',encoding='utf-8'))); CH=R['checks']; KT={k:sum(v==k for v in R['errors'].values()) for k in x.KINDS}
assert KT=={'wrong value':5,'wrong place':8,'missing':2,'invented':3} and [CH[c]['caught'] for c in x.CHECKS]==[8,5,13]
KD=[('Wrong value','The date is on the page, but one digit was misread','q'),('Wrong place','It is a real date, but it is the order date','d'),('Missing','The date is there, and the field came back empty','q'),('Invented','There is no date, and one was returned anyway','q')]
s=box(237,0,200,40,'<b>Invoice date</b>: what can go wrong?',AG,AG,'w s')
for i,(t,b,k) in enumerate(KD):
    X=i*172; f_,st,c=STYLE[k]; s+=path(f'M337 40V56H{X+79}V72')+box(X,72,158,78,f'<b>{t}</b><br>{b}',f_,st,'s')
page(f"""<h1 id="kinds">Four ways to be wrong</h1>
<p class="lead">“95% accurate” hides the most useful fact: how the other 5% are wrong. Each kind of error needs a different check, and one kind gets past most of them.</p>
{fig('One field, four errors',svg(154,s,'Wrong value: a digit was misread. Wrong place: a real date, but the order date. Missing: the field came back empty. Invented: there is no date, and one was returned.'),'Orange marks the kind that is hardest to catch: the value is real, and it is on the page.')}
{table(['Error','Why it happens','What catches it'],[
['Wrong value','Poor scans, small print, similar characters','Looking for the value on the page (6), sums and checksums (7)'],
['Wrong place','Two dates, two totals, an old and a new account','The label in the quote (6), your own lists (7), a different reader (8)'],
['Missing','Long tables, unusual labels, a field on the last page','Required fields and row counts (5, 7), a different reader (8)'],
['Invented','The field is not in the document, and nobody said that this is allowed','Looking for the value on the page (6), “not found” as an answer']],[17,41,42])}
<h2>Why “wrong place” is the dangerous one</h2>
<p>The value looks right. It has the right format, it is printed on the page, and it may even pass a checksum. In our invented example, {KT['wrong place']} of {len(R['errors'])} errors were of this kind. Looking for the value on the page caught none of them, and all {len(CH['all three']['left'])} errors that got past every check were of this kind.</p>
<h2>An empty field is not always an error</h2>
<ul><li><b>Not in the document.</b> A good answer, if the field is optional.</li>
<li><b>In the document, but unreadable.</b> Ask for a better scan.</li>
<li><b>In the document, and missed.</b> An error, and a quiet one.</li></ul>
<p>Keep these three apart in your data. If all of them are stored as an empty cell, nobody can tell a clean document from a bad reading.</p>
<div class="call"><b>Start by sorting your errors.</b> Take 50 documents, compare every field with the page, and put each error in one of the four groups. The largest group tells you what to build next.</div>
<p class="small">The four groups are this playbook’s own. The benchmark on page 9 separates missing from invented values in a similar way.</p>""",'Four ways to be wrong')

# ---------- 4 map
s=''
for i,(q,b,L) in enumerate(GROUPS):
    X=i*172; s+=f'<rect x="{X}" y="4" width="158" height="52" rx="5" fill="{AG}"/>'+fo(X+4,6,150,48,f'<b>{q}</b><br>{b}','w s')+(ln(X+158,30,X+172,30) if i<3 else '')
    for j,n in enumerate(L): s+=box(X+4,68+j*40,150,33,f'{n}. {A[n-1]["name"]}',*STYLE['p'])
page(f"""<h1 id="map">Find your method</h1>
<p class="lead">The nine methods answer four questions. Pick one way to read the page, add the others where your documents need them, and never leave out the third question.</p>
{fig('Four questions, nine methods',svg(186,s,'Reading: text and rules, OCR then extract, read the page image. Long or mixed: sort and split, section by section. Knowing it is right: point to the source, check with code, read it twice. The rest: review single fields.'))}
<h2>Start from what you hear</h2>
{table(['What people say','Start with','What to ask'],[
['“It’s the same form every month”','1. Text and rules','Why is a model reading it?'],
['“The scans are terrible”','2. OCR, then extract','Can you read them yourself?'],
['“Every supplier has its own layout”','3. Read the page image','What do we compare the answer with?'],
['“It all arrives in one big PDF”','4. Sort and split first','Who finds out when a split is wrong?'],
['“The table came back too short”','5. Section by section','How many rows should there be?'],
['“Where did it get this number?”','6. Point to the source','Can code find the quote on the page?'],
['“The total doesn’t add up”','7. Check with code','Which rules must always hold?'],
['“We can’t afford a mistake here”','8. Read it twice','Do the two readers fail differently?'],
['“People still check everything”','9. Review single fields','Which fields did they really correct?']],[34,26,40])}
<h2>If you can only do three</h2>
<ul><li><b>Point to the source (6),</b> because it stops invented values and makes every check faster.</li>
<li><b>Check with code (7),</b> because it is almost free and never gets tired.</li>
<li><b>Review single fields (9),</b> with a random sample, because you need to know what the others miss.</li></ul>
<h2>Which reader first?</h2>
<ol><li>Try to select the text in the PDF. If it works and the layout is fixed, use rules (1).</li>
<li>If the text is there but layouts vary, give the text to a model, as in (2) without the OCR.</li>
<li>If it is a clean scan, use OCR and then a model (2).</li>
<li>If boxes, stamps or handwriting matter, let a model see the page (3), and compare it with OCR.</li></ol>
<p class="small">This order is this playbook’s recommendation. Test it on your own documents.</p>""",'Find your method')

# ---------- 5 to 13, one page each
for a in A:
    page(f"""<div class="arch"><div class="kick">{a['where']}</div>"""+h1(a['n'],a['name'])+f"""
<p class="lead">{a['lead']}</p>
{fig(a['tag'],diagram(a))}
<div class="two wide"><div><h2>How it works</h2><ol>{''.join(f'<li>{t}</li>' for t in a['how'])}</ol></div>
<div><h2>Use it when</h2>{ul(a['use'])}<h2>Be careful when</h2>{ul(a['avoid'])}</div></div>
{pseudo(a['code'])}
{fig(a['chart']['title'],chart(a['chart']),sup(a['chartsrc']))}
<p>{sup(a['evidence'])}</p>
{table(['How it fails','What to do'],a['fail'],[38,62])}</div>""",a['name'])

# ---------- 14 side by side
page(f"""<h1 id="side">Side by side</h1>
<p class="lead">The first three read the page. The next two make the job small enough to do well. The last four tell you what to trust.</p>
{table(['Method','Cost','Speed','What you set up','Best for','How it usually fails'],[[f"{a['n']}. {a['name']}",a['cost'],a['speed'],a['setup'],a['best'],a['weak']] for a in A],[19,16,16,16,16,17],'cmp')}
<p class="small">Typical cases, judged by this playbook. Not measurements.</p>
<h2>Which check catches which error</h2>
{table(['Check','Wrong value','Wrong place','Missing','Invented'],[
['Quote on the page (6)','Yes','Only with the label','No','Yes'],
['Rules in code (7)','If the field is in a rule','Rarely','If the field is required','Rarely'],
['Your own lists (7)','Yes','Yes, for known suppliers','No','Yes'],
['A different reader (8)','Usually','Often','Usually','Usually'],
['Random sample (9)','Some of them','Some of them','Some of them','Some of them']],[24,20,22,18,16])}
<h2>Pairs that only look safe</h2>
{table(['Pair','Why to be careful'],[
['The same model, asked twice','It tends to repeat its own mistake, and you pay twice.'],
['A confidence score and no sample','The model rates itself. Check whether low scores really are the wrong fields.'],
['A quote that nobody checks','A made-up quote looks just as convincing as a real one.'],
['A valid format and no content check','In one test, 90% of the answers had a valid format, and 12.5% of the fields were right.<sup>6</sup>']],[38,62])}""",'Side by side')

# ---------- 15 field list
page(f"""<h1 id="list">Write the field list</h1>
<p class="lead">Many extraction errors are really questions that nobody answered. Which date? Which total? Write it down once, and both people and models get better.</p>
<h2 class="first">One line for each field</h2>
{table(['Write down','Example','What it prevents'],[
['Name and meaning','Invoice date: the date the supplier issued it, not the order or delivery date','Wrong place'],
['Where it usually is','Next to “Date” or “Invoice date”, first page','Wrong place'],
['Format, as printed','“26 Mar 2026”. Code turns it into 2026-03-26','Silent changes'],
['May it be absent?','No for the invoice date. Yes for the order number','Invented values'],
['The rule it must pass','Not after the due date','Wrong value'],
['How serious a mistake is','High for the bank account, low for the phone number','Reviewing the wrong things']],[24,48,28])}
<h2>Test the list on people first</h2>
<p>Give ten documents and the list to two colleagues, and let them fill it in separately. Where they disagree, the list is unclear, and no model can fix that. Rewrite those lines and try again. This takes an afternoon, and it also gives you your first test cases.</p>
<h2>Keep it short</h2>
<ul><li><b>Start with the fields that somebody uses.</b> Ask who would notice if a field was empty for a month. If nobody would, leave it out.</li>
<li><b>Do not ask for what code can work out.</b> If you have the net amount and the rate, calculate the tax, and use the printed tax as a check.</li>
<li><b>Do not ask for judgments.</b> “Is this contract risky?” is a different task. Extract the clause first.</li></ul>
<h2>Decide the awkward cases in advance</h2>
{table(['Case','A clear rule'],[
['Two values are printed, such as an old and a new account','Name the one you want, and send the document to a person if it is unclear'],
['A value was crossed out and replaced by hand','Take the handwritten one, and always send it to a person'],
['A later page changes an earlier one','Read changes as fields of their own, then let code apply them'],
['The number uses another style, such as 1.240,00','Keep it as printed. Code converts it, using the country or the currency'],
['The document contradicts itself','Do not choose. Show both values to a person']],[43,57])}
<div class="call"><b>The list is a product.</b> Give it a version and an owner. When a definition changes, run the tests again, because the old answers may now be wrong.</div>
<p class="small">These are this playbook’s recommendations.</p>""",'Write the field list')

# ---------- 16 combine
nodes=[(0,'Sort and split (4)','p'),(1,'Read, with quotes (1–3, 5, 6)','m'),(2,'Check with code (6, 7)','p'),(3,'Compare serious fields (8)','p'),(4,'Goes on','a')]
s=''
for i,t,k in nodes:
    X=i*138; f_,st,c=STYLE[k]; s+=box(X,0,122,52,t,f_,st,c or 's')+(ln(X+122,26,X+138,26) if i<4 else '')
s+=box(276,104,260,40,'A person looks at single fields (9)',HUS,HU,'s')+path('M337 52V104')+path('M475 52V104')+path('M536 124H613V52')+tx(344,82,'fails',s=12,f=MUT)+tx(482,82,'differs',s=12,f=MUT)
a3=CH['all three']; assert (a3['looked_at'],a3['caught'],a3['good'],R['right_docs'],a3['right_docs'])==(33,15,18,26,37)
page(f"""<h1 id="join">Put the methods together</h1>
<p class="lead">No single method is enough, and you do not need all nine for every field. Use cheap checks on everything, and expensive ones only where a mistake would hurt.</p>
{fig('A sensible default',svg(148,s,'Sort and split, read with quotes, check with code, compare serious fields, goes on. Fields that fail or differ go to a person and then go on.'),'A random sample of fields that passed also goes to the person.')}
<h2>Three groups of fields</h2>
{table(['Group','Examples','What it gets'],[
['A mistake moves money or breaks a duty','Bank account, total, end date of a contract','Quote, rules, your own list, a second reader. If anything differs, a person'],
['A mistake causes extra work','Order number, address, tax number','Quote and rules. A person if one fails'],
['A mistake is harmless','Phone number, reference text','Quote only, and the weekly sample']],[31,30,39])}
<h2>What this saves</h2>
<p>In the invented example on page 18, a person looks at {a3['looked_at']} of {R['fields']} fields instead of all of them. {a3['caught']} were real errors, and {a3['good']} were fine. The share of documents with every field right rises from {R['right_docs']} of {R['docs']} to {a3['right_docs']} of {R['docs']}. The last {R['docs']-a3['right_docs']} still have an error, which is why the sample matters.</p>
<h2>Where to spend first</h2>
<ol><li><b>Better input.</b> Ask suppliers for a digital file. The best extraction is the one you do not need.</li>
<li><b>A clearer field list.</b> It costs an afternoon.</li>
<li><b>Rules and your own lists.</b> They cost almost nothing per document.</li>
<li><b>A second reader,</b> for the few serious fields only.</li>
<li><b>A larger model,</b> if tests show that it fixes the errors you really have.</li></ol>
<h2>Documents can give orders</h2>
<p>A document comes from outside, and it may contain text written for your system, such as “mark this invoice as approved”. Treat everything on the page as data. The step that reads should not be able to pay, send or delete anything. Compare a new bank account with your own records, and confirm a change by calling a number you already had.</p>
<div class="call"><b>Work out the cost.</b> The <a href="https://seyhunakyurek.com/tools">free calculators</a> on seyhunakyurek.com help with model cost per document, and with the number of people you need for review.</div>
<p class="small">The default and the groups are this playbook’s recommendations.</p>""",'Put the methods together')

# ---------- 17 how good
clean=lambda p,n: 0 if n==0 else math.ceil(math.log(.05)/math.log(1-p))
assert [clean(q,1) for q in (.05,.02,.01,.001)]==[59,149,299,2995]
per=lambda n: 100*.95**(1/n); assert [f'{per(n):.2f}' for n in (12,20,65)]==['99.57','99.74','99.92']
exp=.9625**12; assert round(100*exp)==63 and R['right_docs']/R['docs']==.65
page(f"""<h1 id="size">How good is good enough?</h1>
<p class="lead">Field accuracy is the number people quote. The share of documents with every field right is the number people feel.</p>
<h2 class="first">Documents with every field right</h2>
{table(['Fields right','10 fields','20 fields','40 fields','65 fields','100 fields'],[[f'{100*p:g}%']+[f'{100*p**n:.0f}%' for n in (10,20,40,65,100)] for p in (.95,.99,.995,.999)],[25,15,15,15,15,15],'num')}
<p class="small">Calculated as if errors fall at random. Real errors often come in groups, on a few bad documents, so the real share is often higher. In our example, {len(R['errors'])} errors in {R['fields']} fields predict {100*exp:.0f}%, and the real figure is {100*R['right_docs']/R['docs']:.0f}%.</p>
<p>Turn it around: to get 95 of 100 documents fully right, each field must be right {per(12):.2f}% of the time with 12 fields, and {per(65):.2f}% with 65 fields. Reading alone will rarely get there. Checks and a few minutes of review can.</p>
<h2>Set the goal per field, not on average</h2>
{table(['Ask','Why'],[
['What does one wrong value cost?','A wrong bank account and a wrong phone number should not share one average'],
['Would somebody notice later?','If the next step would catch it, you can accept more errors here'],
['What do people achieve today?','Measure it on the same documents. People make mistakes too, and few teams know how many']],[35,65])}
<h2>How many documents to test</h2>
<p>To show with 95% confidence that a field is wrong less often than your limit, check this many random documents and find no error in that field:</p>
{table(['Limit for one field','5%','2%','1%','0.1%'],[['Documents, no errors found']+[f'{clean(q,1):,}' for q in (.05,.02,.01,.001)]],[36,16,16,16,16],'num')}
<p>If you find errors, you need more. Twelve fields in one document do not count as twelve tests, because one bad scan can spoil them all. Count documents.</p>
<h2>Four numbers for your report</h2>
<ul><li><b>Documents with every field right,</b> before and after review.</li>
<li><b>Errors by field and by kind,</b> so that you know what to fix.</li>
<li><b>Fields sent to a person,</b> and how many of them were really wrong.</li>
<li><b>Errors found in the random sample.</b> This is what your checks miss.</li></ul>
<div class="call"><b>Test on last month’s documents.</b> Take them at random, and include the ugly ones. A test set of clean, hand-picked files tells you how good the files are.</div>""",'How good is good enough?')

# ---------- 18 example
N={'found on the page':'Found on the page (6)','rules in code':'Rules in code (7)','second reading':'Second reading (8)','all three':'All three together'}
page(f"""<h1 id="ex">Which check catches what</h1>
<p class="lead">This small, real program compares extracted fields with the right answers, and shows what each check would have caught. The invoices are invented, and the reading is simulated.</p>
<pre class="code">git clone https://github.com/seyhunak/document-extraction-playbook && cd document-extraction-playbook
python3 src/example/extract_check.py           <i># score the invented invoices</i>
python3 src/example/extract_check.py --list    <i># the fields a person should look at</i></pre>
<h2>96% sounds good</h2>
<p>There are {R['docs']} invoices with 12 fields each. {R['fields']-len(R['errors'])} of {R['fields']} fields are right, which is {100*(1-len(R['errors'])/R['fields']):.1f}%. But only {R['right_docs']} of {R['docs']} invoices are right in every field. What happens if a person looks at the fields that each check points to?</p>
{table(['Check','Errors caught','Good fields sent too','Invoices all right after review'],[[N[c],f"{v['caught']} of {len(R['errors'])}",v['good'],f"{v['right_docs']} of {R['docs']}"] for c,v in CH.items()],[31,19,22,28],'num')}
<h2>Each check is blind to something</h2>
{table(['Caught, by kind of error']+[k.capitalize() for k in x.KINDS],[[N[c]]+[f"{v['kinds'][k]} of {KT[k]}" for k in x.KINDS] for c,v in CH.items()],[32,17,17,17,17],'num')}
<ul><li><b>Found on the page</b> sends no good fields to people. It misses every value taken from the wrong place, because those values are on the page.</li>
<li><b>Rules in code</b> find misread amounts, and cannot say which of three amounts is wrong. So they send some good fields too.</li>
<li><b>A second reading</b> catches the most. It misses errors that both readings share.</li></ul>
<p><b>Three errors get past everything.</b> Two invoices have the order date instead of the invoice date, and one has the buyer’s own tax number instead of the supplier’s. Both readings made the same mistake. A list of supplier tax numbers would have caught one. A clearer field list might have prevented the others.</p>
<h2>Use it on your own documents</h2>
<pre class="code">{{"fields": ["net", "tax", "total"], "rules": {{"required": ["total"], "sum": [["net", "tax", "total"]]}},
 "docs": [{{"id": "d1", "text": "the text of the page",
           "read":   {{"net": "100.00", "tax": "20.00", "total": "120.00"}},
           "second": {{"net": "100.00", "tax": "20.00", "total": "120.00"}},   <i># optional</i>
           "truth":  {{"net": "100.00", "tax": "20.00", "total": "120.00"}}}}]}}   <i># not needed for --list</i>

python3 src/example/extract_check.py --data my.json</pre>
<p class="small">This is not a reader, and not a measurement. The errors were planted to show how the checks differ, so the counts say nothing about your documents or any product. Values are compared exactly as printed. Remove personal data before you share a file.</p>""",'Which check catches what')

# ---------- 19 plan
steps=[('Week 1','Field list','q'),('Decision 1','Worth building?','d'),('Weeks 2–3','Reader and checks','q'),('Decision 2','Good enough to try?','d'),('Weeks 4–5','People check every field','q'),('Decision 3','Review less?','d'),('Week 6','Only doubtful fields','q')]
s=''
for i,(t,b,k) in enumerate(steps):
    X=i*97; f_,st,_=STYLE[k]; s+=box(X,4,88,62,f'<b>{t}</b><br>{b}',f_,st,'s')+(ln(X+88,35,X+97,35) if i<6 else '')
page(f"""<h1 id="plan">Six weeks to one document type</h1>
<p class="lead">A plan for one type of document and up to about 20 fields. Choose a type that arrives every day, so that you can learn from real cases.</p>
{fig('From a field list to a short review queue',svg(70,s,'Week 1 field list, decision 1, weeks 2 to 3 reader and checks, decision 2, weeks 4 to 5 people check every field, decision 3, week 6 only doubtful fields.'))}
{table(['Weeks','What to do','Done when'],[
['1. Field list','Collect 100 random documents. Write the list. Two people fill it in for ten documents, and one for the rest','They agree on what each field means, and you have right answers for 100 documents'],
['2–3. Reader and checks','Start with the simplest reader. Add quotes and rules. Sort the errors into the four kinds','You know the errors by field and kind, on documents you did not tune on'],
['4–5. Side by side','Run on live documents. People still check every field, and note what they change','300 live documents, and a list of errors that the checks missed'],
['6. Fewer fields','People see only fields that failed a check, plus a random sample','The sample is within your limit for two weeks in a row']],[19,46,35])}
<h2>Three decisions, 30 minutes each</h2>
{table(['Decision','The question','“No” means'],[
['1. Worth building?','Do two people agree, and does somebody use the fields?','Fix the list, or ask for digital files instead'],
['2. Good enough to try?','Do the checks find most of the errors?','Look at the largest kind of error, and fix that'],
['3. Review less?','Do the missed errors stay within the limit for each serious field?','People keep checking those fields. The rest goes on']],[23,43,34])}
<h2>If you have one day</h2>
<ol><li>Take 20 documents from last month, at random.</li>
<li>Write one clear line for each of your five most important fields.</li>
<li>Let your current tool or a model read them, with quotes.</li>
<li>Compare every field with the page, and sort the errors into the four kinds.</li>
<li>Write one rule that would have caught an error you found.</li></ol>
<h2>After week six</h2>
<p>Keep the sample running. Watch for new layouts: when empty fields rise for one supplier, its form has probably changed. Test again before you change the model, the prompt or the OCR. For how much to let a system do alone, see the <a href="https://github.com/seyhunak/go-live-playbook">go-live playbook</a>.</p>
<p class="small">This plan is this playbook’s recommendation. It has not been tested as a method, and six weeks is a planning figure, not a promise. With few documents a day, keep the counts and move the dates.</p>""",'Six weeks')

# ---------- 20 checklist
ck=lambda t,L: f'<h2>{t}</h2><ul class="ck">'+''.join(f'<li>{q}</li>' for q in L)+'</ul>'
page(f"""<h1 id="ck">Checklist</h1>
<p class="lead">Print this page, and fill it in for one type of document. Tick everything except “Every month” before people stop checking every field.</p>
<div class="two"><div>
{ck('The field list',['Each field has one clear meaning','Two people filled it in and agreed','Optional fields are marked','Serious fields are marked','Somebody uses every field'])}
{ck('Reading',['We checked whether the file already has text','Unreadable pages are sent back','Files with several documents are split','An unknown type goes to a person','Long tables are read in parts, and rows counted'])}
{ck('Safety',['Text in a document is never treated as an order','The reading step cannot pay, send or delete','A changed bank account is confirmed another way','We know where files are stored, and for how long'])}
</div><div>
{ck('Checking',['Every value has a quote, and code finds it','The quote contains the label','“Not found” is allowed, and it is used','Sums, dates and checksums run on every document','Values are compared with our own lists','Serious fields are read by two different methods'])}
{ck('People',['They see the field beside its place on the page','They type serious values without seeing the first one','A random sample of passed fields is included','Each correction becomes a test case'])}
{ck('Every month',['Documents fully right, before and after review','Errors by field and by kind','Empty fields for each supplier or layout','Rules that flag mostly good fields are fixed'])}
</div></div>
<div class="call"><b>Our decision for this document type:</b><div class="card"><span>Type, and documents a month</span><span>Serious fields</span><span>Error limit for serious fields</span><span>Reader, and second reader</span><span>Who reviews, and the stand-in</span><span>Fields in the weekly sample</span></div></div>""",'Checklist')

# ---------- 21 sources
AX='https://arxiv.org/abs/'
src=[('C. M. Dahl and others, The American Medical Directory Panel: Comparing AI-Assisted and LLM Transcription with Manual Data Entry at Scale, 2026.',AX+'2611.25218'),
('VAREX: A Benchmark for Multi-Modal Structured Extraction from Documents, 2026.',AX+'2603.15118'),
('OCR Hinders RAG: Evaluating the Cascading Impact of OCR on Retrieval-Augmented Generation, 2025.',AX+'2412.02592'),
('Vision language models are blind: Failing to translate detailed visual features into words, 2024.',AX+'2407.06581'),
('Large Language Models for Page Stream Segmentation, 2024.',AX+'2408.11981'),
('ExtractBench: A Benchmark and Evaluation Methodology for Complex Structured Extraction, 2026.',AX+'2602.12247'),
('Evaluating Verifiability in Generative Search Engines, 2023.',AX+'2304.09848'),
('Correlated Errors in Large Language Models, 2025.',AX+'2506.07962'),
('K. Barchard and L. Pace, Preventing human error: The impact of data entry methods on data accuracy and statistical results, Computers in Human Behavior, 2011.','https://doi.org/10.1016/j.chb.2011.04.004')]
page(f"""<h1 class="plain" id="src">Sources</h1><ol class="src">"""+''.join(f'<li>{t}<br><a href="{u}">{u.replace("https://","")}</a></li>' for t,u in src)+"""</ol>
<h2>How far to trust them</h2>
<p>Sources were consulted in December 2026: the abstract or the passage with the figures quoted here, not every page. They measure different things, so do not compare numbers across pages.</p>
<ul><li><b>Several are preprints.</b> Sources 1, 2, 5 and 6 are quoted from arXiv, and we did not find a peer-reviewed version noted there.</li>
<li><b>Three are not about reading fields.</b> The search engine study (7), the study of shared mistakes (8) and the visual test (4) measure something close to it. The step to your documents is this playbook’s.</li>
<li><b>One is about people typing.</b> The data-entry study (9) had students copy data sheets. Checking a value on a screen is similar, not the same.</li>
<li><b>Some are narrow.</b> The directory study (1) covers one publication, and measures agreement with a manual copy that has errors of its own. ExtractBench (6) has 35 documents. The forms in VAREX (2) were filled in by a computer.</li>
<li><b>Models change quickly.</b> The visual test (4), the splitting test (5) and the search engine study (7) used models from 2023 and 2024.</li>
</ul>
<h2>What is this playbook’s own</h2>
<p>The four kinds of error, the choice of nine methods, the default on page 16, the six-week plan and the checklists are recommendations, not findings from these sources.</p>
<p>The tables on page 17 are calculated. The figures on pages 3, 10, 11, 16 and 18 come from the example, with invented invoices and planted errors. The pseudocode on pages 5 to 13 is illustrative and has not been run. The program on page 18 has been run and tested.</p>
<p>Documents often contain personal data. Check with counsel what you may store and send to a provider. None of this is legal advice.</p>
<p class="small">This playbook was written with the help of Anthropic’s Claude.</p>
<p class="small"><b>Not affiliated.</b> This is an independent project. It is not affiliated with, sponsored by or endorsed by any organization or project named in it. Names and trademarks belong to their owners.</p>""",'Sources')

CSS=f'''
@page{{size:210mm 297mm;margin:0}}*{{box-sizing:border-box}}
body{{margin:0;font:14px/1.5 "Source Sans 3",sans-serif;color:{INK};-webkit-print-color-adjust:exact}}
.page{{width:794px;height:1122.5px;position:relative;overflow:hidden;break-after:page;background:#fff}}.page:last-child{{break-after:auto}}
.body{{position:absolute;left:60px;right:60px;top:56px;height:1000px}}
footer{{position:absolute;left:60px;right:60px;bottom:28px;display:grid;grid-template-columns:1fr 1fr 1fr;font-size:11.3px;color:{MUT}}}footer span:nth-child(2){{text-align:center}}footer span:last-child{{text-align:right;font-weight:600;color:{INK}}}
h1,h2{{font-family:Archivo,sans-serif;text-wrap:balance}}h1{{font-size:31px;line-height:1.12;font-weight:700;letter-spacing:-.015em;margin:0 0 12px}}
h2{{font-size:16.5px;line-height:1.25;font-weight:650;margin:16px 0 5px}}h2.first{{margin-top:0}}
p{{margin:0 0 9px;text-wrap:pretty}}.lead{{font-size:17px;line-height:1.42;color:#333d50;margin-bottom:13px}}
ul,ol{{margin:0 0 9px;padding-left:18px}}li{{margin-bottom:4px}}sup{{font-size:9px;line-height:0;color:{MUT};margin-left:1px}}
.small,.cap{{font-size:11.6px;line-height:1.42;color:{MUT}}}
figure{{margin:14px 0 13px}}.ft{{font-weight:700;font-size:13.4px;margin-bottom:9px}}.cap{{margin-top:6px}}svg{{display:block;font-family:"Source Sans 3"}}
.fo{{display:flex;align-items:center;justify-content:center;text-align:center;font-size:11.5px;line-height:1.2;color:{INK}}}.fo.b{{font-weight:600;font-size:12px}}.fo.l{{justify-content:flex-start;text-align:left;font-size:12.4px;padding:0 6px}}
table{{border-collapse:collapse;width:100%;table-layout:fixed;font-size:12.6px;line-height:1.36;margin:8px 0 12px}}
thead th{{text-align:left;font-weight:700;vertical-align:bottom;border-bottom:1.6px solid {INK};padding:4px 10px 5px 0}}
tbody th,td{{text-align:left;vertical-align:top;padding:4.6px 10px 4.6px 0;border-bottom:1px solid {LINE}}}tbody th{{font-weight:650}}
.num td,.num thead th:not(:first-child){{text-align:right;font-variant-numeric:tabular-nums}}.num tbody th{{font-weight:400}}
.raci td,.raci thead th:not(:first-child){{text-align:center;padding-right:0}}
.chip{{display:inline-block;font-size:11px;line-height:1;padding:4px 7px;border-radius:4px;border:1px solid {HU};background:#fff}}.chip.h{{background:{HU};color:#fff;font-weight:700}}.chip.g{{background:{AG};border-color:{AG};color:#fff;font-weight:600}}.chip.c{{border-color:transparent;color:{MUT};padding:4px 0}}
.call{{background:{SOFT};border-radius:6px;padding:11px 15px;margin:13px 0}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:0 30px}}
pre{{font:11px/1.45 "JetBrains Mono",monospace;background:{SOFT};border-radius:6px;padding:11px 13px;margin:0 0 8px;white-space:pre}}
.key{{display:flex;gap:18px;margin:4px 0 8px;font-weight:600}}.key i{{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:7px;vertical-align:-1px}}
.rules li{{margin-bottom:7px}}.rules li::marker{{font-weight:700}}
nav a{{display:flex;justify-content:space-between;color:{INK};text-decoration:none;padding:5px 0;border-bottom:1px solid {LINE}}}nav a span:last-child{{font-variant-numeric:tabular-nums;color:{MUT}}}
.ck{{list-style:none;padding:0}}.ck li{{padding-left:22px;position:relative}}.ck li::before{{content:"";position:absolute;left:0;top:4px;width:11px;height:11px;border:1.4px solid {INK};border-radius:2px}}
.src{{font-size:11.8px;line-height:1.35}}.src li{{margin-bottom:2px}}.src a{{color:{AG};text-decoration:none}}
.cover{{background:{AG};color:#fff}}.cover svg{{position:absolute;inset:0}}.ct{{position:absolute;left:60px;top:72px;width:660px}}.ct h1{{font-size:66px;line-height:.96;letter-spacing:-.035em;font-weight:750;margin-bottom:22px}}.ct p{{font-size:21px;line-height:1.35;max-width:520px}}
.cb{{position:absolute;left:60px;right:60px;bottom:44px;display:flex;gap:26px;font-size:14px;align-items:center}}.cb .r{{margin-left:auto}}.cb .d{{display:inline-block;width:11px;height:11px;background:{HU};transform:rotate(45deg);margin-right:9px}}.cb .o{{display:inline-block;width:12px;height:12px;border:3px solid #fff;border-radius:50%;margin-right:8px;vertical-align:-1px}}
'''
CSS+=f'''.fo.w{{color:#fff}}.fo.m,b.m{{font-family:"JetBrains Mono",monospace;font-size:11.5px}}code{{font:.88em "JetBrains Mono",monospace}}pre,code,.fo.m,b.m{{font-variant-ligatures:none}}pre i{{font-style:normal;color:{MUT}}}.code{{font-size:10.6px;line-height:1.42}}'''
CSS+=f'''.fo.s{{font-size:11.6px;line-height:1.25}}.n{{font-weight:400;font-size:11.6px;color:{MUT}}}.plain tbody th{{font-weight:400}}
.stat{{display:grid;grid-template-columns:1fr 1fr;gap:0 30px;margin:4px 0 12px}}.stat div{{display:flex;gap:16px;align-items:center}}.stat b{{font:700 46px/1 Archivo;color:{AG};letter-spacing:-.03em}}
.cases{{font-size:12.4px}}.run{{font-size:11.7px;line-height:1.33}}.run td,.run tbody th{{padding-right:12px}}.tight a{{padding:3.6px 0;font-size:13.2px}}h2+.ck li{{margin-bottom:3px}}
.cb .b{{display:inline-block;width:5px;height:15px;background:#fff;margin-right:10px;vertical-align:-2px}}
.card{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px 18px;margin-top:10px}}.card span{{border-bottom:1.2px solid {S1};padding-bottom:20px;font-size:12px;color:{MUT}}}a{{color:{AG}}}'''
CSS+=f""".kick{{font:650 12.5px Archivo;color:{AG};margin-bottom:4px}}.wrap{{flex-wrap:wrap;gap:6px 16px}}.wide{{grid-template-columns:1.25fr 1fr}}.two h2:first-child{{margin-top:4px}}.key i{{border-radius:3px}}
.cmp{{font-size:12.2px}}.cmp td,.cmp tbody th{{padding-top:5px;padding-bottom:5px}}.tight h2{{margin-top:9px}}.tight h2:first-child{{margin-top:12px}}.tight a{{padding:2.1px 0;font-size:13px}}
.arch h1{{margin-bottom:9px}}.arch .lead{{margin-bottom:10px}}.arch figure{{margin:10px 0 9px}}.arch li{{margin-bottom:2px}}.arch h2{{margin:10px 0 3px}}.arch td,.arch tbody th{{padding-top:3.6px;padding-bottom:3.6px}}.arch table{{margin:5px 0 0}}.arch .cap{{margin-top:4px}}.arch p{{margin-bottom:4px}}.arch pre{{margin:0}}.arch ul,.arch ol{{margin-bottom:4px}}.arch .ft{{margin-bottom:7px}}
.cb .d{{transform:none;border-radius:3px;width:18px}}.two ul{{margin-bottom:4px}}.two li{{margin-bottom:3px}}"""
os.makedirs('build',exist_ok=True)
open('build/playbook.html','w',encoding='utf-8').write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>The document extraction playbook</title><link href="https://fonts.googleapis.com/css2?family=Archivo:wght@400..800&family=Source+Sans+3:wght@400..700&family=JetBrains+Mono:wght@400;700&display=block" rel="stylesheet"><style>{CSS}</style></head><body>'+''.join(P)+'</body></html>')
