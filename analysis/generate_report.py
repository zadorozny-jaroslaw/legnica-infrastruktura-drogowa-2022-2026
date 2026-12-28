"""Odtworzenie raportu v1.0.0 na podstawie danych CSV.
Układ i część opisowa są właściwe dla stanu danych z 28.12.2026.
Przy aktualizacji danych należy zaktualizować wnioski, daty i opisy.
"""
import argparse
from pathlib import Path
import os, math, numpy as np
from model import ROOT, by_year, matched_november, read_csv, project_costs
SPORZADZONO='15:39'
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from matplotlib.font_manager import FontProperties
from xml.sax.saxutils import escape

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--out",type=Path,default=ROOT / "build")
args=parser.parse_args()
outdir=args.out.resolve()
outdir.mkdir(parents=True,exist_ok=True)
TMP=str(outdir / "wykresy")
os.makedirs(TMP,exist_ok=True)
OUT=str(outdir / "raport.pdf")
system_fonts=Path("/usr/share/fonts/truetype/dejavu")
fallback_fonts=Path(matplotlib.get_data_path()) / "fonts" / "ttf"
for name, filename in [('DV','DejaVuSans.ttf'),('DVB','DejaVuSans-Bold.ttf'),('DVI','DejaVuSans-Oblique.ttf')]:
    font=system_fonts/filename
    if not font.is_file(): font=fallback_fonts/filename
    pdfmetrics.registerFont(TTFont(name,str(font)))
pdfmetrics.registerFontFamily('DV',normal='DV',bold='DVB',italic='DVI',boldItalic='DVB')
NAVY='#17334C'; TEAL='#007D83'; BLUE='#3C648B'; SLATE='#64778A'; AMBER='#B47733'; INK='#23374A'; MUTED='#536779'; LIGHT='#EDF3F5'; BORDER='#D3DFE4'; PALE='#F4F7F9'
H,W=A4[1],A4[0]; M=44; CW=W-2*M
c=canvas.Canvas(OUT,pagesize=A4,pageCompression=1)
c.setTitle('Infrastruktura drogowa Legnicy 2022–2026 | analiza nakładów i efektów')
c.setAuthor('');c.setSubject('Analiza porównawcza budżetu i rezultatów rzeczowych, stan na 28 grudnia 2026')
page=0; y=0
def col(x): return HexColor(x)
def fmt(x,d=2): return f'{x:,.{d}f}'.replace(',',' ').replace('.',',')
def pc(x,d=1): return fmt(x,d)+'%'
def ch(a,b): return (b/a-1)*100
def p(txt,size=10.15,leading=14, color=INK,bold=False,space=7,width=None,x=None):
    global y
    st=ParagraphStyle('p',fontName='DVB' if bold else 'DV',fontSize=size,leading=leading,textColor=col(color),spaceAfter=0,allowWidows=0,allowOrphans=0)
    par=Paragraph(txt,st); w=width or CW; xx=x if x is not None else M
    _,h=par.wrap(w,H)
    par.drawOn(c,xx,y-h);y-=h+space
    return h
def caption(txt): p(txt,8.2,11.3,MUTED,space=10)
def sub(txt): 
    global y
    y-=3;p(txt,13.2,17,NAVY,True,space=7)
def hr():
    global y
    c.setStrokeColor(col(BORDER));c.line(M,y,M+CW,y);y-=12
def note(title,txt):
    global y
    st=ParagraphStyle('note',fontName='DV',fontSize=10.0,leading=14,textColor=col(INK))
    para=Paragraph('<b>'+title+'</b> '+txt,st);_,h=para.wrap(CW-25,H)
    c.setFillColor(col(LIGHT));c.roundRect(M,y-h-23,CW,h+23,6,fill=1,stroke=0)
    c.setFillColor(col(TEAL));c.rect(M,y-h-23,3,h+23,fill=1,stroke=0)
    para.drawOn(c,M+13,y-h-10);y-=h+33
def table(headers, rows, widths, font=9.0, rightcols=None, emphasize=None):
    global y
    rightcols=rightcols or []; emphasize=emphasize or []
    def obj(v,header=False,right=False):
        st=ParagraphStyle('cell',fontName='DVB' if header else 'DV',fontSize=font if not header else font-0.1,leading=font*1.35,textColor=white if header else col(INK),alignment=TA_RIGHT if right else TA_LEFT)
        return Paragraph(str(v),st)
    data=[[obj(v,True,i in rightcols) for i,v in enumerate(headers)]]
    data += [[obj(v,False,i in rightcols) for i,v in enumerate(row)] for row in rows]
    t=Table(data,colWidths=widths,hAlign='LEFT')
    ts=[('BACKGROUND',(0,0),(-1,0),col(NAVY)),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('LINEBELOW',(0,0),(-1,0),.5,col(NAVY))]
    for r in range(1,len(data)):
        ts += [('BACKGROUND',(0,r),(-1,r),col(PALE if r%2 else '#FFFFFF')),('LINEBELOW',(0,r),(-1,r),.4,col(BORDER))]
        if r-1 in emphasize: ts += [('BACKGROUND',(0,r),(-1,r),col('#E7EFF3'))]
    t.setStyle(TableStyle(ts));_,h=t.wrap(CW,H);t.drawOn(c,M,y-h);y-=h+10
def image(name,h):
    global y
    c.drawImage(os.path.join(TMP,name+'.png'),M,y-h,width=CW,height=h,mask='auto');y-=h+5
def begin(kicker,title,subtitle=None):
    global page,y
    page+=1
    c.setFillColor(col(NAVY));c.rect(0,H-8,W,8,fill=1,stroke=0)
    c.setFont('DVB',8);c.setFillColor(col(TEAL));c.drawString(M,H-30,'LEGNICA  |  INFRASTRUKTURA DROGOWA')
    c.setFont('DV',8);c.setFillColor(col(MUTED));c.drawRightString(W-M,H-30,'2022–2026  /  28.12.2026')
    y=H-55
    p(kicker.upper(),8.8,11,TEAL,True,space=6)
    p(title,22,27,NAVY,True,space=8)
    if subtitle: p(subtitle,10,14,MUTED,space=11)
def end():
    global y
    print(f'Page {page} bottom: {y:.1f}');
    if y<46: raise RuntimeError(f'Page {page} overflows at y={y:.1f}')
    c.setStrokeColor(col(BORDER));c.line(M,38,W-M,38)
    c.setFont('DV',8);c.setFillColor(col(MUTED));c.drawString(M,24,'Raport analityczny  •  Stan danych: 28 grudnia 2026 r.')
    c.setFont('DVB',8);c.drawRightString(W-M,24,f'{page:02d}')
    c.showPage()
def cards(items):
    global y
    h=105; gap=9; w=(CW-gap*(len(items)-1))/len(items)
    for i,(v,l,detail) in enumerate(items):
        x=M+i*(w+gap)
        c.setFillColor(col(PALE));c.roundRect(x,y-h,w,h,7,fill=1,stroke=0)
        c.setFillColor(col(TEAL));c.setFont('DVB',21);c.drawString(x+10,y-30,v)
        for t,ss,lead,yy,cc in [(l,9,12,y-39,NAVY),(detail,8.1,10.6,y-80,MUTED)]:
            s=ParagraphStyle('card',fontName='DVB' if t==l else 'DV',fontSize=ss,leading=lead,textColor=col(cc))
            pp=Paragraph(t,s);_,hh=pp.wrap(w-20,H);pp.drawOn(c,x+10,yy-hh)
    y-=h+12
def sources_line(i,title,desc,url):
    global y
    st=ParagraphStyle('src',fontName='DV',fontSize=9.2,leading=12.8,textColor=col(INK))
    txt=f'<b>[{i}] {escape(title)}</b> — {escape(desc)}. <a href="{escape(url)}" color="{TEAL}"><u>Dokument źródłowy</u></a>'
    pp=Paragraph(txt,st);_,h=pp.wrap(CW,H);pp.drawOn(c,M,y-h);y-=h+7

annual=by_year()
years=np.array([r["year"] for r in annual])
def arr(rows,key): return np.array([float(r[key]) for r in rows])
rp=arr(annual,"repair_plan_pln")/1e6
re=arr(annual,"repair_execution_pln")/1e6
cap=arr(annual,"investment_execution_pln")/1e6
total=arr(annual,"all_road_chapters_execution_pln")/1e6
early=arr(annual,"early_plan_pln")/1e6
non_r=arr(annual[:4],"repair_nonexp_pln")/1e6
non_c=arr(annual[:4],"investment_nonexp_pln")/1e6
def nov_row(row):
    return np.array([float(row[k]) for k in ("repair_execution_pln","investment_execution_pln","all_road_chapters_execution_pln")])/1e6
n25,n26=matched_november()
nov25,nov26=nov_row(n25),nov_row(n26)
plan25n=float(n25["repair_plan_pln"])/1e6
defl=arr(annual[:4],"price_index_2022")
real=arr(annual[:4],"repair_2022_prices_pln")/1e6
infra=read_csv("infrastruktura.csv")
network=arr(infra,"public_roads_km")
gmina=arr(infra,"municipal_roads_km")
hard=arr(infra,"municipal_hard_km")
improved=arr(infra,"municipal_improved_km")
hard_area=arr(infra,"municipal_hard_area_thousand_m2")
cycle=arr(infra,"cycle_roads_km")
lights=arr(infra,"lights_count")
drain=arr(infra,"stormwater_km")
population=arr(infra,"registered_residents")
road_perkm=arr(annual[:4],"public_repair_per_existing_km_pln")
perpop=arr(annual[:4],"repair_per_registered_resident_pln")
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.labelcolor':MUTED,'xtick.color':INK,'ytick.color':MUTED,'axes.edgecolor':BORDER,'figure.facecolor':'white','axes.facecolor':'white','axes.titleweight':'bold','axes.titlecolor':NAVY,'legend.frameon':False,'savefig.dpi':180})
def grid(ax):
    ax.set_axisbelow(True);ax.grid(axis='y',color='#DFE7EA',lw=.8);ax.tick_params(length=0)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,0 if abs(x-round(x))<1e-8 else 1)))
def save(fig,name):
    fig.savefig(os.path.join(TMP,name+'.png'),dpi=180,facecolor='white',bbox_inches=None,pad_inches=0.1)
    plt.close(fig)
def bar_labels(ax,bars,d=1,fs=9):
    for b in bars:
        h=b.get_height()
        ax.text(b.get_x()+b.get_width()/2,h+ax.get_ylim()[1]*.015,fmt(h,d),ha='center',va='bottom',fontsize=fs,color=INK,fontweight='bold')
# charts: 1 early vs updated plan; 2 repair plan vs actual; 3 mix; 4 matched periods
x=np.arange(5);yr=['2022','2023','2024','2025','2026*']
fig,ax=plt.subplots(figsize=(7.1,3.05));fig.subplots_adjust(left=.085,right=.99,top=.88,bottom=.18)
a=ax.bar(x-.18,early,.35,color=SLATE,label='Plan z początku roku');b=ax.bar(x+.18,rp,.35,color=TEAL,label='Plan na koniec okresu')
ax.set_ylim(0,39);grid(ax);ax.set_xticks(x,yr);ax.legend(loc='upper left',ncol=2,fontsize=9);ax.set_ylabel('mln zł');bar_labels(ax,a,2,8.2);bar_labels(ax,b,2,8.2);save(fig,'plans')
fig,ax=plt.subplots(figsize=(7.1,3.1));fig.subplots_adjust(left=.08,right=.99,top=.88,bottom=.18)
a=ax.bar(x-.19,rp,.37,color='#BBCBD3',label='Plan po zmianach');b=ax.bar(x+.19,re,.37,color=TEAL,label='Wydatki wykonane')
ax.set_ylim(0,39);grid(ax);ax.set_xticks(x,yr);ax.legend(loc='upper left',ncol=2,fontsize=9);ax.set_ylabel('mln zł');bar_labels(ax,a,2,8.3);bar_labels(ax,b,2,8.3);save(fig,'execution')
fig,ax=plt.subplots(figsize=(7.1,3.18));fig.subplots_adjust(left=.09,right=.99,top=.87,bottom=.16)
xx=np.arange(4);a=ax.bar(xx,re[:4],.58,color=TEAL,label='Usługi remontowe (§4270)');b=ax.bar(xx,cap[:4],.58,bottom=re[:4],color=BLUE,label='Inwestycje (605x i 6370)');other=total[:4]-re[:4]-cap[:4];ax.bar(xx,other,.58,bottom=re[:4]+cap[:4],color='#C9D4DD',label='Pozostałe wydatki')
ax.set_ylim(0,130);grid(ax);ax.set_xticks(xx,years[:4]);ax.set_ylabel('mln zł');ax.legend(loc='upper center',bbox_to_anchor=(.5,1.12),ncol=3,fontsize=8)
for i in range(4):
    ax.text(i,total[i]+2,fmt(total[i],1),ha='center',color=INK,fontsize=9,fontweight='bold')
    ax.text(i,re[i]+cap[i]/2,fmt(cap[i],1),ha='center',va='center',color='white',fontsize=9,fontweight='bold')
save(fig,'mix')
fig,ax=plt.subplots(figsize=(7.1,2.7));fig.subplots_adjust(left=.095,right=.99,top=.86,bottom=.20)
xx=np.arange(3);a=ax.bar(xx-.19,nov25,.37,color=SLATE,label='I–XI 2025');b=ax.bar(xx+.19,nov26,.37,color=TEAL,label='I–XI 2026');ax.set_ylim(0,82);grid(ax);ax.set_xticks(xx,['Remonty','Inwestycje','Wszystkie wydatki']);ax.set_ylabel('mln zł');ax.legend(loc='upper left',ncol=2,fontsize=9);bar_labels(ax,a,2,8.8);bar_labels(ax,b,2,8.8);save(fig,'matched')
fig,ax=plt.subplots(figsize=(7.1,2.6));fig.subplots_adjust(left=.085,right=.99,top=.85,bottom=.20)
a=ax.bar(np.arange(4)-.19,re[:4],.37,color=SLATE,label='Ceny bieżące');b=ax.bar(np.arange(4)+.19,real,.37,color=TEAL,label='Ceny stałe 2022');ax.set_ylim(0,12.5);grid(ax);ax.set_xticks(np.arange(4),years[:4]);ax.set_ylabel('mln zł');ax.legend(loc='upper left',ncol=2,fontsize=9);bar_labels(ax,a,2,8.5);bar_labels(ax,b,2,8.5);save(fig,'real')
fig,ax=plt.subplots(figsize=(7.1,2.7));fig.subplots_adjust(left=.085,right=.99,top=.86,bottom=.20)
a=ax.bar(np.arange(4)-.19,100*non_r/re[:4],.37,color=TEAL,label='Remonty');b=ax.bar(np.arange(4)+.19,100*non_c/cap[:4],.37,color=BLUE,label='Inwestycje');ax.set_ylim(0,48);grid(ax);ax.set_xticks(np.arange(4),years[:4]);ax.set_ylabel('% wykonania');ax.legend(loc='upper left',ncol=2,fontsize=9);bar_labels(ax,a,1,8.3);bar_labels(ax,b,1,8.3);save(fig,'nonexp')
fig,axs=plt.subplots(1,2,figsize=(7.1,2.55));fig.subplots_adjust(left=.095,right=.98,top=.83,bottom=.19,wspace=.31)
for ax,vs,lab,cc in [(axs[0],road_perkm/1000,'tys. zł / km dróg publicznych',BLUE),(axs[1],perpop,'zł / zameldowanego mieszkańca',TEAL)]:
    bars=ax.bar(np.arange(4),vs,.57,color=cc);ax.set_ylim(0,max(vs)*1.25);grid(ax);ax.set_xticks(np.arange(4),years[:4],fontsize=9);ax.set_title(lab,fontsize=9.2);bar_labels(ax,bars,1,8.4)
save(fig,'intensity')
fig,ax=plt.subplots(figsize=(7.1,2.65));fig.subplots_adjust(left=.085,right=.99,top=.85,bottom=.18)
histrows=read_csv('budowa_przebudowa.csv');histbuild=arr(histrows,'construction_km');histrebuild=arr(histrows,'reconstruction_km');hist=histbuild+histrebuild
xx=np.arange(7);ax.bar(xx,histbuild,.57,color=TEAL,label='Budowa');ax.bar(xx,histrebuild,.57,bottom=histbuild,color=BLUE,label='Przebudowa');ax.set_ylim(0,9);grid(ax);ax.set_xticks(xx,np.arange(2017,2024));ax.set_ylabel('km');ax.legend(loc='upper right',ncol=2,fontsize=9)
for i,v in enumerate(hist): ax.text(i,v+.13,fmt(v,1),ha='center',color=INK,fontsize=9,fontweight='bold')
save(fig,'historical')
fig,axs=plt.subplots(2,2,figsize=(7.1,3.82));fig.subplots_adjust(left=.09,right=.96,top=.90,bottom=.10,wspace=.30,hspace=.64)
for ax,v,lab,cc in [(axs[0,0],network,'Drogi publiczne (km)',BLUE),(axs[0,1],cycle,'Drogi rowerowe (km)',TEAL),(axs[1,0],lights,'Punkty oświetleniowe (szt.)',BLUE),(axs[1,1],drain,'Kanalizacja deszczowa (km)',TEAL)]:
    ax.plot(np.arange(4),v,color=cc,marker='o',lw=2.3);span=np.ptp(v);pad=max(span*.38,max(v)*.005);ax.set_ylim(min(v)-pad,max(v)+pad);ax.set_xticks(np.arange(4),years[:4],fontsize=8.5);grid(ax);ax.set_title(lab,fontsize=9.7)
    for i,z in enumerate(v): ax.text(i,z+pad*.19,fmt(z,0 if lab.startswith('Punkty') else 1),ha='center',va='bottom',fontsize=8,color=INK,fontweight='bold')
    ax.set_xlim(-.35,3.35)
save(fig,'network')
fig,axs=plt.subplots(1,2,figsize=(7.1,2.55));fig.subplots_adjust(left=.09,right=.99,top=.83,bottom=.19,wspace=.30)
safety=read_csv('bezpieczenstwo.csv');coll=arr(safety,'collisions');acc=arr(safety,'accidents')
for ax,vs,lab,cc in [(axs[0],coll,'Kolizje',BLUE),(axs[1],acc,'Wypadki',TEAL)]:
    bars=ax.bar(np.arange(5),vs,.58,color=cc);ax.set_ylim(0,max(vs)*1.25);grid(ax);ax.set_xticks(np.arange(5),np.arange(2020,2025),fontsize=8.4);ax.set_title(lab,fontsize=10);bar_labels(ax,bars,0,8.1)
save(fig,'safety')

# page 1
begin('Raport analityczny','Infrastruktura drogowa<br/>Legnicy 2022–2026','Wydatki, wykonanie budżetu, skala prac i efekty rzeczowe. Analiza porównawcza na podstawie publicznej dokumentacji.')
p('Data sporządzenia: <b>28 grudnia 2026 r., godz. '+SPORZADZONO+' CET.</b><br/>Dane finansowe: pełne lata 2022–2025 oraz stan na 30 listopada 2026 r.<br/>Dane rzeczowe: raporty roczne do 2025 r. i komunikaty programowe z 2026 r.',10.3,16,space=16)
cards([('3,40×','Wzrost wydatków na usługi remontowe','2025 względem 2023, nominalnie'),('−19,6%','Wydatki w trzech rozdziałach drogowych','2025 względem 2023'),('>12 km','Drogi objęte programem','2024–2025, według miasta')])
sub('Najważniejsze ustalenia')
p('<b>Finanse.</b> W latach 2022–2025 wydatki w §4270 rosły z 2,12 do 10,25 mln zł. Jednocześnie zmieniała się struktura nakładów: w 2023 r. dominowało finansowanie inwestycji. Sama dynamika remontów nie opisuje całej aktywności drogowej. [1–4]')
p('<b>Efekty.</b> Dostępne są dane o długości sieci drogowej, infrastrukturze towarzyszącej i wybranych przedsięwzięciach. Wzrost nakładów nie stanowi jednak samodzielnego pomiaru liczby odbiorów, metrów kwadratowych napraw ani jakości nawierzchni. [10–17]')
p('<b>Rok 2026.</b> Do końca listopada wykonano 9,64 mln zł wydatków w §4270, wobec 2,85 mln zł w analogicznym okresie 2025 r. Pełny wynik roku pozostaje otwarty. [5, 7]')
note('Wniosek ogólny.', 'Wzrost finansowania remontów jest udokumentowany, ale ocena relacji koszt–efekt wymaga porównywalnych jednostek rzeczowych. Nie ma podstaw do automatycznego utożsamiania wyższych lub niższych wydatków z większą lub mniejszą efektywnością.')
sub('Układ raportu')
p('2–5  Finanse, wykonanie, struktura i ceny<br/>6–9  Sieć drogowa, kilometry, inwestycje, bezpieczeństwo i efektywność<br/>10–11  Źródła i dokumentacja<br/>12  Podsumowanie według lat i kontekst kadencji',9.4,14,space=0)
end()
# Page 2
begin('01 / Zakres i weryfikacja','Plan budżetu a jego zmiany','Porównanie kwot §4270 w rozdziałach 60015, 60016 i 60017. Wszystkie wartości nominalne.')
sub('Zakres klasyfikacji')
p('Rozdziały 60015 (drogi publiczne w miastach na prawach powiatu, z wyłączeniem gminnych), 60016 (drogi publiczne gminne) i 60017 (drogi wewnętrzne). §4270 oznacza zakup usług remontowych, nie wyłącznie wymianę nawierzchni. W dalszej analizie inwestycje oznaczają sumę paragrafów 6050, 6057, 6059 i 6370 w tych rozdziałach. [1–7]')
table(['Rok','Stan planu wczesnego','Plan wczesny<br/>mln zł','Plan na koniec okresu<br/>mln zł','Zmiana<br/>%'],[[str(yr[i]),'31 III' if i<2 else '31 I',fmt(early[i]),fmt(rp[i]),pc(ch(early[i],rp[i]))] for i in range(5)], [52,114,106,135,CW-407],rightcols=[2,3,4],emphasize=[2,4])
caption('Źródła: [1–7, 22–25]. W 2026 r. plan na 30 XI; dla 2022–2025 plan na 31 XII. Wczesny plan jest planem po zmianach na podaną datę, a niekoniecznie kwotą pierwotnej uchwały budżetowej.')
image('plans',218)
caption('Wykres 1. Ewolucja planu remontowego (mln zł). *2026: stan na 30 XI. Źródła: [1–7, 22–25].')
p('Wczesne plany: 2026/2023 = <b>'+fmt(early[4]/early[1],2)+'×</b>; 2026/2025 = <b>+'+pc(ch(early[3],early[4]))+'</b>. Zaokrąglone wartości 1,65; 1,28; 3,84; 11,10 i 21,55 mln zł znajdują potwierdzenie w Rb-28S. Różne daty wczesnych sprawozdań ograniczają ścisłą porównywalność; w latach 2022 i 2023 jest to koniec I kwartału, później styczeń.')
note('Znaczenie.', 'Plan jest limitem wydatków w danym stanie dokumentacji. Może być zwiększany, zmniejszany lub przenoszony w ciągu roku; nie jest liczbą zrealizowanych prac. Porównanie planów nie zastępuje porównania wykonania.')
end()
# Page 3
begin('02 / Realizacja budżetu','Faktyczne wydatki i wykonanie','Korekty rocznych sprawozdań Rb-28S oraz najnowszy dostępny raport miesięczny 2026.')
table(['Rok','Plan po zmianach<br/>mln zł','Wykonano<br/>mln zł','Wykonanie planu','Zmiana wykonania r/r'],[[str(yr[i]),fmt(rp[i]),fmt(re[i]),pc(re[i]/rp[i]*100),'—' if i==0 or i==4 else ('+' if re[i]>re[i-1] else '')+pc(ch(re[i-1],re[i]))] for i in range(5)], [64,115,111,103,CW-393],rightcols=[1,2,3,4],emphasize=[2,4])
caption('Źródła: [1–4, 7]. 2026: I–XI, nieporównywalne z pełnym 2025 r.; brak rocznej dynamiki r/r.')
image('execution',221)
caption('Wykres 2. Usługi remontowe: plan i wykonanie. *2026: I–XI. Źródła: [1–4, 7].')
sub('Porównanie identycznych okresów: styczeń–listopad')
table(['Wskaźnik §4270','2025 I–XI','2026 I–XI','Zmiana'],[
['Plan (mln zł)',fmt(plan25n),fmt(rp[4]),'+'+pc(ch(plan25n,rp[4]))],
['Wykonanie (mln zł)',fmt(nov25[0]),fmt(nov26[0]),'+'+pc(ch(nov25[0],nov26[0]))],
['Wykonanie planu',pc(nov25[0]/plan25n*100),pc(nov26[0]/rp[4]*100),'+'+fmt(100*(nov26[0]/rp[4]-nov25[0]/plan25n),1)+' p.p.']],[190,104,104,CW-398],rightcols=[1,2,3])
caption('Źródła: [5, 7]. Plan dotyczy całego roku, według stanu na koniec listopada.')
p('W 2025 r. różnica między wykonaniem rocznym i listopadowym wyniosła 7,40 mln zł (72,2% wyniku rocznego). Pokazuje to koncentrację rozliczeń na końcu roku; nie daje podstaw do prognozowania analogicznego skoku w 2026 r. [4–5]',9.8,14)
end()
# Page 4
begin('03 / Struktura wydatków','Remonty to tylko część nakładów','Rozdziały 60015, 60016, 60017: wykonane wydatki, w mln zł.')
table(['Rok','§4270','Inwestycje¹','Remonty + inwestycje','Wszystkie wydatki²'],[[str(yr[i]),fmt(re[i]),fmt(cap[i]),fmt(re[i]+cap[i]),fmt(total[i])] for i in range(5)],[60,88,103,127,CW-378],rightcols=[1,2,3,4],emphasize=[2,4])
caption('¹ Paragrafy 6050, 6057, 6059, 6370. ² Wszystkie paragrafy w trzech rozdziałach, nie cały dział Transport i łączność. 2026: I–XI. Źródła: [1–4, 7].')
image('mix',187)
caption('Wykres 3. Struktura nakładów w pełnych latach. Etykiety: suma rozdziałów i wydatki inwestycyjne. Źródła: [1–4].')
sub('2023 a 2025: różne tendencje')
p('Usługi remontowe: <b>+'+pc(ch(re[1],re[3]))+'</b>; wydatki inwestycyjne: <b>'+pc(ch(cap[1],cap[3]))+'</b>; suma remontów i wybranych inwestycji: <b>'+pc(ch(re[1]+cap[1],re[3]+cap[3]))+'</b>; wszystkie wydatki: <b>'+pc(ch(total[1],total[3]))+'</b>. Największe wydatki inwestycyjne z analizowanych pełnych lat odnotowano w 2023 r. [2, 4]')
image('matched',151)
caption('Wykres 4. Porównanie I–XI 2025 i I–XI 2026. Inwestycje: '+pc(ch(nov25[1],nov26[1]))+'; wszystkie wydatki: '+pc(ch(nov25[2],nov26[2]))+'. Źródła: [5, 7].')
end()
# Page 5
begin('04 / Ceny i harmonogram','Siła nabywcza i rozliczenia','Korekta o zmiany cen robót budowlanych oraz wpływ wydatków niewygasających.')
p('Według GUS ceny produkcji budowlano-montażowej w budowie obiektów inżynierii lądowej i wodnej wzrosły średnio w roku: 2023 o 11,2%, 2024 o 6,5%, 2025 o 3,3%. Łączny wzrost względem 2022 r. wynosi '+pc((defl[-1]-1)*100)+'. Jest to krajowy indeks branżowy, nie lokalny koszyk ofert przetargowych. [8]')
image('real',166)
caption('Wykres 5. Wydatki §4270 nominalnie i po deflacji do cen 2022 r. Źródła: [1–4, 8], obliczenia własne.')
p('W 2025 r. wykonanie §4270 było '+fmt(re[3]/re[1],2)+' razy większe nominalnie i '+fmt(real[3]/real[1],2)+' razy większe realnie niż w 2023 r. Suma remontów i inwestycji po korekcie o ten sam indeks była niższa o '+pc(-ch((re[1]+cap[1])/defl[1],(re[3]+cap[3])/defl[3]))+'. Nie oszacowano całorocznego deflatora 2026.')
sub('Środki niewygasające z końcem roku')
image('nonexp',174)
caption('Wykres 6. Wydatki niewygasające jako % wykonania danej kategorii (kolumny 12 i 7 Rb-28S). Źródła: [1–4, 9].')
p('W 2024 r. w inwestycjach wykazano 23,19 mln zł takich wydatków; w 2025 r. w remontach 3,93 mln zł, czyli '+pc(non_r[3]/re[3]*100)+' ich rocznego wykonania. Środki te mogą finansować wykonanie w następnym roku w trybie art. 263 ustawy o finansach publicznych. Ujęcie budżetowe nie jest równoznaczne z odbiorem robót w danym roku. [3–4, 9]')
note('Interpretacja.', 'Skorygowanie o inflację przybliża zmianę realnych nakładów, lecz nie mierzy faktycznych kosztów jednostkowych. Niewygasające wydatki wymagają odrębnego śledzenia wykonania rzeczowego i rozliczenia.')
end()
# Page 6
begin('05 / Wskaźniki zasobu','Skala sieci i intensywność nakładów','Jednolite szeregi z raportów o stanie miasta, dane na koniec roku.')
table(['Wskaźnik','2022','2023','2024','2025','Zmiana<br/>2023–25'],[
['Drogi publiczne ogółem (km)',*[fmt(v,1) for v in network],pc(ch(network[1],network[3]))],
['Drogi gminne (km)',*[fmt(v,1) for v in gmina],pc(ch(gmina[1],gmina[3]))],
['Gminne – naw. twarda (km)',*[fmt(v,2) if i==0 else fmt(v,1) for i,v in enumerate(hard)],pc(ch(hard[1],hard[3]))],
['Udział naw. twardej',*[pc(v/g*100) for v,g in zip(hard,gmina)],fmt((hard[3]/gmina[3]-hard[1]/gmina[1])*100,1)+' p.p.'],
['Gminne – naw. ulepszona (km)',*[fmt(v,1) for v in improved],pc(ch(improved[1],improved[3]))],
['Pow. twarda gminnych (tys. m²)',*[fmt(v,1) for v in hard_area],'+'+pc(ch(hard_area[1],hard_area[3]))],
['Mieszkańcy zameldowani',*[fmt(v,0) for v in population],pc(ch(population[1],population[3]))]
],[177,65,65,65,65,CW-437],font=8.6,rightcols=[1,2,3,4,5])
caption('Źródła: [10–13]. Nawierzchnia twarda i ulepszona to kategorie ewidencyjne; powierzchnia i długość są stanami zasobu, a nie sumą robót wykonanych w roku.')
image('intensity',181)
caption('Wykres 7. Intensywność wydatków. Lewy: §4270 tylko w rozdz. 60015 i 60016 / km dróg publicznych. Prawy: §4270 w 3 rozdziałach / liczba zameldowanych. Nie są to koszty budowy jednego kilometra ani obciążenie podatnika. Źródła: [1–4, 10–13].')
p('W latach 2023–2025 długość gminnych dróg o twardej nawierzchni wzrosła o 1,2 km, lecz jej powierzchnia zwiększyła się o 120 tys. m². Rozbieżność wskazuje, że należy sprawdzić szerokość jezdni, zmiany ewidencji i klasyfikację nawierzchni. Wzrostu powierzchni zasobu nie wolno utożsamiać z powierzchnią odnowionej nawierzchni.')
p('Wydatki remontowe w przeliczeniu na km istniejącej publicznej sieci wzrosły z '+fmt(road_perkm[1]/1000,1)+' tys. zł (2023) do '+fmt(road_perkm[3]/1000,1)+' tys. zł (2025). Mierzy to intensywność finansowania, nie efektywność wykonania.')
end()
# Page 7
begin('06 / Efekty rzeczowe','Kilometry dróg i zakres programu','Rozróżnienie budowy, przebudowy, remontu oraz dróg objętych pracami.')
image('historical',188)
caption('Wykres 8. Długość wybudowanych i przebudowanych odcinków dróg w latach 2017–2023. Źródło: aktualizacja planu transportowego, tab. 4.8 [14].')
p('Dla lat 2017–2023 suma wynosi 18,3 km (budowa 5,0 km, przebudowa 13,3 km). Średnia roczna 2,61 km, mediana 1,30 km, zakres od 0,4 do 7,6 km. W latach 2022–2023 łącznie wykazano 1,7 km. Seria nie obejmuje wszystkich remontów cząstkowych ani pełnego zakresu utrzymania.')
table(['Okres','Wielkość rzeczowa','Zakres informacji'],[
['2022','0,4 km','Przebudowa; brak nowej budowy w szeregu [14].'],
['2023','1,3 km','0,1 km budowy i 1,2 km przebudowy [14].'],
['2024–2025','25 ulic; ponad 12 km','Łączne podsumowanie programu drogowego z 17 XII 2025; nie podział na lata [16].'],
['2026','ponad 12 km','Drogi objęte programem, w tym zadania w toku; komunikat z grudnia 2026 [17].']
],[98,138,CW-236],font=9.2)
caption('Lata 2022–2023 i okresy programu nie mają identycznej definicji, dlatego nie zestawiono ich w jednym szeregu liczbowym.')
p('W podsumowaniu 2026 r. wymieniono m.in. prace na ul. Poznańskiej, Działkowej i budowę ronda na ul. Jaworzyńskiej, natomiast część odcinków ul. Nowodworskiej, Górniczej, Radosnej i Iwaszkiewicza pozostawała w toku. [17]',9.8,14)
sub('Legnicki Program Drogowy')
p('W sierpniu 2024 r. zaprezentowano wieloletni program na lata 2024–2029: ponad 120 zadań, ponad 60 km dróg oraz nakłady szacowane na ponad 320 mln zł. Są to założenia programu, a nie wartości już wykonane. [15]')
note('Wniosek.', 'Komunikaty dokumentują poszerzenie skali programu, lecz nie pozwalają wyliczyć jednolitej dynamiki liczby ukończonych kilometrów między 2023, 2024, 2025 i 2026 r. Bez ewidencji odcinków istnieje ryzyko powtórnego liczenia tych samych ulic lub etapów.')
end()
# Page 8
begin('07 / Infrastruktura i bezpieczeństwo','Rezultaty poza samą jezdnią','Wskaźniki zasobu miejskiego oraz dane o bezpieczeństwie – odrębne od nakładów na §4270.')
image('network',250)
caption('Wykres 9. Stany zasobu na koniec roku. Oś Y każdego panelu ma odrębną skalę. Źródła: [10–13].')
p('W latach 2023–2025 sieć dróg rowerowych zwiększyła się o 10,9 km (+23,2%), oświetlenie o 297 punktów (+5,2%), a kanalizacja deszczowa o 3,6 km (+4,2%). Spośród przyrostu sieci rowerowej w 2025 r. (9,1 km) 7,5 km przypisano zadaniu ZDP (82,4%), 1,0 km al. Rzeczypospolitej i 0,6 km ul. Mickiewicza. [11–13]')
p('W raportach wykazano też 2,99 km stref uspokojonego ruchu w 2024 r. oraz 2,70 km w 2025 r. Obejmują one odrębne działania poprawiające warunki ruchu; nie są długością wszystkich przebudowanych dróg. [12–13]')
image('safety',166)
caption('Wykres 10. Kolizje i wypadki z miejskiej diagnozy na podstawie danych KMP za 2020–2024. Źródło: [20].')
p('Łączna liczba odnotowanych zdarzeń spadła z 1 188 (2022) do 959 (2024), tj. o 19,3%. Tendencja spadkowa kolizji rozpoczęła się przed 2024 r. Nie ustalono związku przyczynowego z remontami: wpływ mogą mieć natężenie ruchu, organizacja, kontrole i struktura podróży. Brak zweryfikowanej w tej samej definicji serii 2025–2026.',9.8,14)
end()
# Page 9
begin('08 / Inwestycje i efektywność','Koszt, zakres i cykl realizacji','Przykłady z dokumentacji miejskiej pokazują, dlaczego proste porównania kosztu ulicy lub kilometra mogą być mylące.')
projects=[r for r in project_costs() if r["reference_year"]=="2025"]
cost_sum=sum(float(r["cost_pln"]) for r in projects)
funding_sum=sum(float(r["funding_pln"]) for r in projects)
project_rows=[[r["project"][0].upper()+r["project"][1:],fmt(float(r["cost_pln"])/1e6),fmt(float(r["funding_pln"])/1e6),pc(float(r["funding_share_pct"]))] for r in projects]
project_rows.append(["Razem (4 zadania)",fmt(cost_sum/1e6),fmt(funding_sum/1e6),pc(funding_sum/cost_sum*100)])
table(['Zadanie (rozliczenia/status 2025)','Koszt zadania<br/>mln zł','Dofinansowanie<br/>mln zł','Udział'],project_rows,[212,103,123,CW-438],rightcols=[1,2,3],emphasize=[4])
caption('Źródło: [13], rozdz. 5.2.1. Kwoty łączne dla zadań, nie wyłącznie płatności roku 2025; udział dofinansowania = kwota dofinansowania / koszt zadania.')
p('<b>Przykład skali jednostkowej.</b> Przebudowa ul. Sikorskiego (2023) kosztowała 12,92 mln zł przy długości 0,572 km i 8 768 m² nawierzchni asfaltowej; iloraz całej wartości kontraktu to ok. 22,58 mln zł/km lub 1 473 zł/m². Nie jest to cena asfaltowania – koszt obejmuje szerszy zakres. Ul. Wiślana: 1,71 mln zł / 191,19 m, ok. 8,97 mln zł/km. Różnice wynikają m.in. z zakresu, geometrii i infrastruktury towarzyszącej; nie są rankingiem gospodarności. [11, 13, 19]')
sub('Cykl wieloletni: Zbiorcza Droga Południowa, etap III')
p('Umowę o wartości 88,70 mln zł zawarto 29 marca 2022 r. W 2023 r. trwały roboty; w 2024 r. uzyskano pozwolenia na użytkowanie dla czterech części, przy czym dwa odbiory końcowe przesunięto na 2025 r. W raporcie za 2025 r. ujęto zakończenie zadania. Zakres ok. 5,4 km, wraz z infrastrukturą towarzyszącą, pokazuje rozłożenie etapów na kolejne lata. [11–13, 18]')
sub('Liczba pozycji rzeczowych w raporcie za 2025 r.')
p('W rozdziale 5.2.1 wyszczególniono 23 pozycje po rozbiciu pakietu sześciu przebudów na odcinki: <b>14</b> opisano jako wykonane lub zakończone (60,9%), <b>1</b> jako wykonany etap I (4,3%), <b>6</b> jako roboty z zakończeniem przewidzianym na 2026 r. (26,1%) i <b>2</b> jako zadania projektowe (8,7%). Jest to klasyfikacja opisu zadań, nie liczba protokołów odbioru ani wskaźnik terminowości całego programu. [13, s. 136–141]')
sub('Co oznacza większy budżet przy nieznanym wolumenie?')
p('Realne wydatki §4270 wzrosły w 2025 r. względem 2023 r. '+fmt(real[3]/real[1],2)+' razy. Poniżej scenariusze przy hipotetycznej zmianie jednolitego, porównywalnego wolumenu wykonanych robót; to test matematyczny, a nie pomiar.')
ratio=real[3]/real[1]
table(['Wolumen robót 2025 / 2023','1,5×','2×','3×','4×','5×'],
[['Zmiana realnego kosztu jednostkowego',*[('+' if ratio/m>1 else '')+pc((ratio/m-1)*100) for m in [1.5,2,3,4,5]]]], [187,64,64,64,64,CW-443],font=8.8,rightcols=[1,2,3,4,5])
caption('Koszt jednostkowy 2025/2023 = realne wydatki 2025/2023 ÷ wolumen 2025/2023. Przy wzroście wolumenu ok. 3,09× koszt jednostkowy byłby niezmieniony. Założenie: identyczny zakres, jakość i moment rozliczenia.')
end()

S={int(r["source_id"]):(r["title"],r["details"],r["url"]) for r in read_csv("zrodla.csv")}
begin('09 / Dokumentacja','Źródła i metodologia','Stan kwerendy: 28 grudnia 2026 r. Numery w nawiasach kwadratowych odsyłają do dokumentów. Odnośniki są aktywne.')
p('<b>Metoda finansowa:</b> zsumowanie wierszy rozdziałów 60015, 60016, 60017; kolumny 5 (plan po zmianach), 7 (wykonanie) i 12 (niewygasające). Dynamiki liczono na kwotach niezaokrąglonych, a wyniki przedstawiono w mln zł i procentach. Wydatki pozostałe = suma rozdziałów minus §4270 i wybrane paragrafy inwestycyjne. Nie dodawano wydatków niewygasających do wykonania. Obliczenia realne: nominalne wydatki / skumulowany indeks cen GUS, 2022 = 1.')
sub('Sprawozdawczość budżetowa i ceny')
for i in range(1,10): sources_line(i,*S[i])
sub('Plany na początku poszczególnych lat')
for i in range(22,26): sources_line(i,*S[i])
end()
begin('09 / Dokumentacja','Źródła rzeczowe i zakres danych','Dokumenty urzędowe, materiały dotyczące programu oraz dane o infrastrukturze.')
for i in range(10,22): sources_line(i,*S[i])
sub('Granice porównania')
p('Raporty o stanie miasta przedstawiają stany ewidencyjne i opisy zadań, często o wieloletnim harmonogramie. Nie zawierają jednolitego rocznego wykazu powierzchni, rodzaju robót, kosztów i odbiorów dla wszystkich ulic. Komunikat [17] jest źródłem wtórnym, a wartość „ponad 12 km” dotyczy dróg objętych programem, nie wyłącznie odebranych. Zaokrąglenia w raportach rocznych zachowano.')
end()
# final page
begin('10 / Wnioski','Podsumowanie według lat','Ocena na podstawie porównywalnych danych finansowych, wskaźników rzeczowych i ciągłości przedsięwzięć.')
table(['Okres i administracja','Ustalenia'],[
['2022–2023<br/><b>Tadeusz Krzakowski</b>','Wydatki §4270: 2,12 i 3,01 mln zł. W 2023 r. inwestycje osiągnęły 102,59 mln zł, najwyższą wartość w pełnych latach badania. Realizowano duże projekty wieloletnie, w tym ZDP. W jednolitym szeregu długości budowy i przebudowy odnotowano łącznie 1,7 km.'],
['2024<br/><b>Rok przejściowy</b>','Zmiana prezydenta 7 V 2024 r. Budżet istniejący na początku roku i decyzje następcze, a także odziedziczone kontrakty, wpływały na wynik. Wykonanie §4270: 5,48 mln zł; inwestycje: 57,92 mln zł, w tym 23,19 mln zł wydatków niewygasających. Uruchomiono wieloletni program drogowy.'],
['2025<br/><b>Maciej Kupaj</b>','Pierwszy pełny rok sprawowania urzędu. Wykonanie §4270: 10,25 mln zł, inwestycje: 63,60 mln zł. Wzrost wydatków remontowych względem 2023 r. wystąpił także realnie. Wzrosła m.in. długość sieci rowerowej; część efektów była związana z zadaniami rozpoczętymi wcześniej.'],
['2026<br/><b>Maciej Kupaj</b>','Do 30 XI: wykonanie §4270 9,64 mln zł, plan 33,78 mln zł. W identycznym okresie 2025 r. wykonanie wynosiło 2,85 mln zł. Wynik całoroczny nie jest jeszcze znany; dane programowe nie są pełną ewidencją ukończonych robót.']
],[159,CW-159],font=9.2,emphasize=[1])
caption('Źródła: [1–7, 10–18, 21]. Rok 2024 przypisano obu administracjom; nie dzielono wydatków proporcjonalnie do miesięcy sprawowania urzędu.')
sub('Wskaźniki potrzebne do pełnej oceny efektywności')
p('1. Roczna liczba odebranych zadań i odcinków (z identyfikatorem, statusem i datą odbioru). 2. Km i m² faktycznie wyremontowanej nawierzchni – osobno remonty cząstkowe, nakładki, przebudowy i budowy. 3. Koszt/m² i koszt/km w jednorodnych grupach robót, w cenach stałych. 4. Udział środków własnych i zewnętrznych oraz końcowa wartość kontraktu wobec wartości początkowej. 5. Terminowość, gwarancje, usterki oraz okresowe pomiary stanu nawierzchni i bezpieczeństwa (w relacji do natężenia ruchu). 6. Oddzielna ewidencja etapów przygotowania, finansowania, podpisania umowy, realizacji i odbioru.',9.5,13.6)
note('Konkluzja.', 'W badanym okresie nastąpiło przesunięcie struktury nakładów w stronę usług remontowych i odnotowano konkretne zmiany w infrastrukturze. Dane finansowe nie wykazują jednak same w sobie proporcjonalnego wzrostu wykonanych prac ani poprawy gospodarności. Na podstawie dostępnych materiałów nie można bezstronnie ustalić rankingu efektywności poszczególnych administracji. Rok 2024 i inwestycje wieloletnie wymagają szczególnej ostrożności przy interpretacji.')
end()
c.save()
print(OUT)
print('pages:',page)
print('overall available', total, 'repair rate',re/rp*100, 'real',real)
