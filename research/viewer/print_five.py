"""Optional PDF export. Requires ReportLab and Liberation fonts. No network or GPU."""
from datetime import datetime, timezone
from pathlib import Path
import csv
import os

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT=Path(__file__).resolve().parents[1]
for name,family,weight in [('sans','Sans','Regular'),('bold','Sans','Bold'),('mono','Mono','Regular'),
                           ('serif','Serif','Regular'),('italic','Serif','Italic')]:
    face=Path('/usr/share/fonts')/('liberation-'+family.lower()+'-fonts')/('Liberation'+family+'-'+weight+'.ttf')
    pdfmetrics.registerFont(TTFont(name,str(face)))
os.environ.setdefault('SOURCE_DATE_EPOCH',str(int(datetime(2026,12,27,22,30,tzinfo=timezone.utc).timestamp())))
W,H=A4
L,R=42,W-42
B=R-L
ink='#162F2A'
paper='#FCFAF2'
green='#006556'
rust='#913D23'
pale='#E4EFE7'
faint='#F1EEDF'
gray='#4C6159'
line='#C5CEC3'
soft='#FACEA7'
white='#FFFFFF'
p=Canvas(str(ROOT/'Five-Brief.pdf'),pagesize=A4,pageCompression=1,invariant=1)
p.setTitle('The Maya Sky | Five consecutive warnings?')
p.setSubject('Testing the boundaries of five eclipse warnings, Dresden D53a and three restart rules')
p.setAuthor('The Maya Sky')
p.setCreator('The Maya Sky')
links={
    'SLUB · D53a':'https://digital.slub-dresden.de/id280742827/56',
    'Justeson & Lowry':'https://doi.org/10.1126/sciadv.adt9039',
    '2026 correction':'https://doi.org/10.1126/sciadv.aem8465',
    'Guthe · Table II':'https://www.gutenberg.org/files/42346/42346-h/42346-h.htm#table_2',
    'D57a':'https://digital.slub-dresden.de/id280742827/60',
    'Madrid · Tables 3–5':'https://articles.adsabs.harvard.edu/pdf/1997JHAS...28...17B#page=15',
    'Xultun · p. 715':'https://www.latinamericanstudies.org/maya/maya-astronomical-tables.pdf#page=2',
    'Milbrath 2017':'https://doi.org/10.1017/S0956536117000189',
    'Stela A · p. 86':'https://www.famsi.org/research/copan/monuments/CopanMonumentManualPart1.pdf#page=86',
    'UNAM · Villaseñor':'https://repositorio.unam.mx/contenidos/81795',
    'Grube · Fig. 11e':'https://classicmayan.org/portal/doc/248',
    'Copán · Table 7':'https://camjol.info/index.php/CE/article/download/17083/20356#page=13',
    'NASA · 701–800':'https://eclipse.gsfc.nasa.gov/LEcat5/LE0701-0800.html',
    'NASA · exceptions':'https://eclipse.gsfc.nasa.gov/LEcat5/LE-0299--0200.html',
    'NASA · solar':'https://eclipse.gsfc.nasa.gov/SEcat5/SEcatalog.html',
    'JPL Horizons':'https://ssd.jpl.nasa.gov/horizons/manual.html',
    'NASA · lunar':'https://eclipse.gsfc.nasa.gov/LEcat5/LEcatalog.html'
}


def records(name):
    with (ROOT/'results'/'five'/(name+'.csv')).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def box(x,y,w,h,col):
    p.setFillColor(HexColor(col))
    p.rect(x,H-y-h,w,h,stroke=0,fill=1)


def rule(x,y,r,col=line,weight=.65):
    p.setStrokeColor(HexColor(col))
    p.setLineWidth(weight)
    p.line(x,H-y,r,H-y)


def circle(x,y,r,fill,stroke=None,w=1):
    p.setLineWidth(w)
    p.setStrokeColor(HexColor(stroke or fill))
    p.setFillColor(HexColor(fill))
    p.circle(x,H-y,r,fill=1,stroke=int(stroke is not None))


def label(x,y,s,size=10,face='sans',color=ink,align='l',maxw=None):
    s=str(s)
    width=pdfmetrics.stringWidth(s,face,size)
    if maxw is not None: assert width<=maxw,(s,width,maxw)
    a=x-{'l':0,'c':.5,'r':1}[align]*width
    assert a>=L-1 and a+width<=R+1,(x,s,a+width)
    p.setFont(face,size)
    p.setFillColor(HexColor(color))
    p.drawString(a,H-y,s)
    return width


def para(y,s,x=L,w=B,size=11.1,leading=15.8,face='sans',color=ink,end=731):
    lines=simpleSplit(s,face,size,w)
    for i,t in enumerate(lines):
        label(x,y+i*leading,t,size,face,color,maxw=w+.2)
    bottom=y+leading*(len(lines)-1)
    assert bottom+size*.25<end,(bottom,end,lines)
    return bottom


def section(y,title):
    label(L,y,title,19.7,'serif',green)


def page(n,chapter,title,desc):
    box(0,0,W,H,paper)
    p.bookmarkPage('p'+str(n))
    p.addOutlineEntry(title,'p'+str(n))
    rule(L,34,R,ink,1)
    circle(L+7,51,6.7,green)
    circle(L+9.5,49,5.3,paper)
    label(L+22,54,'THE MAYA SKY',9.8,'bold',ink)
    label(R,54,'04   /   '+chapter.upper(),9,'mono',rust,'r')
    label(L,103,title,32.2,'serif',ink,maxw=B)
    para(132,desc,size=14.3,face='serif',leading=18.4,color=gray,end=179)


def finish(n,files,refs):
    rule(L,746,R)
    label(L,762,files,8.6,'mono',gray,maxw=B)
    x=L
    for ref in refs:
        d=label(x,785,ref,9.2,'bold',green)
        rule(x,788,x+d,green,.5)
        p.linkURL(links[ref],(x,H-790,x+d,H-775),relative=0,thickness=0)
        x+=d+22
    label(L,811,'Independent research    /    27 December 2026',8.6,'sans',gray)
    label(R,811,f'{n:02d}   /   06',9.0,'mono',rust,'r')
    p.showPage()


def table(y,headers,values,widths,row=26,align=None,shade=(),sz=10.5):
    assert abs(sum(widths)-B)<.2
    for j,arr in enumerate([headers,*values]):
        assert len(arr)==len(widths)
        fill=ink if j==0 else pale if j in shade else faint if j%2 else paper
        box(L,y,B,row,fill)
        x=L
        for i,(s,w) in enumerate(zip(arr,widths)):
            a=(align or ('l'+'c'*(len(widths)-1)))[i]
            q={'l':x+9,'r':x+w-9,'c':x+w/2}[a]
            face='bold' if not j or j in shade else 'sans' if i==0 else 'mono'
            label(q,y+.5*row+3.6,s,9.4 if not j else sz,face,
                  white if not j else green if j in shade else ink,a,w-12)
            x+=w
        y+=row
    rule(L,y,R)
    return y


def strip(y,description,ms,states,edge=False):
    label(L+14,y+3.5,description,10.5,'bold',ink,maxw=111)
    gap=(B-169)/(len(ms)-1)
    x0=L+137
    rule(x0,y,R-32,line,1.3)
    for i,(m,v) in enumerate(zip(ms,states,strict=True)):
        x=x0+i*gap
        if v<0:p.setDash(2.5,2)
        circle(x,y,15,green if v==1 else paper,green if v==1 else gray,.95)
        p.setDash()
        if edge and i in (0,len(ms)-1):
            p.setLineWidth(.85)
            p.setStrokeColor(HexColor(rust))
            p.circle(x,H-y,17.8,stroke=1,fill=0)
        label(x,y+3.3,m,9.6,'mono',white if v==1 else ink,'c')


def band(y,h,heading,s):
    box(L,y,B,h,pale)
    label(L+14,y+22,heading,11.1,'bold',green)
    para(y+42,s,L+14,B-28,10.5,14.1,end=y+h-4)


def intro():
    page(1,'Question','Five consecutive warnings?',
         'A proposed sequence of five in the Madrid Codex reaches month 23. The two proposed Dresden runs span 24 moons each.')
    box(L,181,B,149,faint)
    label(L+14,202,'LUNATIONS FROM THE FIRST POSITION',8.7,'mono',gray)
    strip(237,'Madrid proposal',[0,6,12,17,23],[1]*5)
    strip(288,'Strict five',[0,6,12,18,24],[1]*5)
    label(L+14,318,'The short third interval changes the endpoint by one whole Moon.',9.7,'sans',gray)
    section(365,'What would count as evidence?')
    para(389,'Five alerts at six-month intervals span 24 lunations. To demonstrate that the series stopped there, the previous and next positions must both be excluded. A calendar with five intervals has six endpoints.',end=433)
    section(471,'D53a, column 4 falls at month 23')
    para(495,'The day triplet begins on 1 Cimi. Adding the neighboring intervals gives 679 days. In the reference reading the column connects other dates. In the alternatives it begins a group of six or seven. The two groups of five appear elsewhere.',end=540)
    band(566,100,'Finding  /  The exact warning rule remains unconfirmed',
         'Madrid gives a mixed sequence. Copán supplies a relative interval of 23 in one reading. An ordinary lunar calendar can make the same 679 days. No separate text examined marks all five warnings at six-month intervals and both boundaries.')
    para(695,'Read the manuscript tests first, then compare the simulated sky and restart rules. The results distinguish interpretations and cannot establish a prediction by a particular observer.',size=10.6,leading=14.4,color=gray)
    finish(1,'FIVES.md   /   five.html   /   FIVE_SOURCES.md',['SLUB · D53a','Justeson & Lowry','2026 correction'])


def plate():
    page(2,'Dresden','The two missing neighbors',
         'Use the repaired first day names and require one 23.55-day interval. If month 23 is active, months 106 and 241 must be left out.')
    rows=records('three_sections')
    box(L,180,B,202,faint)
    label(L+14,200,'FIVE-SWAP READING    /    ALIGNED AT 135-MONTH INTERVALS',8.8,'mono',gray)
    for j in range(3):
        rr=[w for w in rows if int(w['section'])==j+1]
        strip(235+j*51,['I     Five','II    Five','III   Six'][j],[w['month'] for w in rr],
              [int(w['band5']) if w['written']=='1' else -1 for w in rr])
    label(L+14,370,'Filled   selected        Open   left out        Dashed   absent from the written sequence',9.3,'sans',gray)
    section(418,'Why do the first two runs shrink?')
    para(441,'Subtract the expected interval between eclipse seasons at each column. The adjusted first days of 23 and 106 are 24.67 days apart. For 23 and 241 it is 25.56. Both exceed 23.55. Each group has six written entries and we require at least five.',end=488)
    para(508,'All 14,580 allowed lists with 23 under the two local repairs require both fives. Without the day constraints there are even five 55-position lists with 23, only 11- or 17-month jumps between runs, and no group of five.',end=552)
    band(573,109,'The internal control  /  Month 340',
         'A third section has a written predecessor at 340. Reconstruct the two unwritten neighbors 70 and 205 with ordinary 29- or 30-day moons and both fall inside a full window containing 23 and the respective five. Adding them changes 5 / 5 / 6 to 6 / 6 / 6. Their use would be an extra assumption.')
    para(707,'Column 23 on D57a is month 135. A one-day disagreement there affects which other positions can share the window with D53a.',size=10.3,leading=13.7,color=gray)
    finish(2,'FIVE_METHODS.md   /   results/five/three_sections.csv   /   results/five/counts.csv',
           ['Guthe · Table II','D57a','Justeson & Lowry'])


def madrid():
    page(3,'External witnesses','The closest published parallel',
         'In 1997, Bricker, Bricker and Wulfing proposed five consecutive solar eclipses for Madrid 12b–18b. Their construction uses intervals from Dresden.')
    dates=records('bbw_targets')
    table(184,['Eclipse','Target days','Table 3','Civil day','Uxmal · Gregorian'],
          [[w['order'],w['target_min']+('–'+w['target_max'] if w['target_max']!=w['target_min'] else ''),
            w['hypothetical'],w['actual'],w['gregorian']] for w in dates],[64,105,85,87,B-341],row=23)
    para(344,'Days count from 13 Manik. The first actual date misses its marker by two days. None of the five global eclipses meets the primary four-site solar criterion.',size=10.4,leading=14.1,color=gray,end=374)
    section(403,'How much does the calendar narrow the choice?')
    para(428,'With two days of tolerance at each target, 9 of 301 candidate sequences from 900–1500 fit the assigned passages on catalog dates. Requiring no intervening eclipse leaves 924 and 964. Requiring the seasonal markers at exact columns leaves neither. Allowing one column of error leaves 924.',end=492)
    section(529,'Xultun offers a calendar control')
    para(553,'The last well-preserved totals allow 14,950 completions in 27 steps of 177 or 178 days. Repeated on a circle, every completion contains the 709-day pattern. It is easy to make such an interval without marking five warnings.',end=599)
    band(617,105,'Count what the evidence supplies',
         'The Madrid intervals are 177, 177, 148 and 177 days in the hypothetical sequence. Five semesters at Xultun would be five steps, with six endpoints. Neither observation independently requires the two Dresden runs.')
    finish(3,'MADRID.md   /   results/five/bbw_scan.csv   /   results/five/xultun_counts.csv',
           ['Madrid · Tables 3–5','Milbrath 2017','Xultun · p. 715'])


def stelae():
    page(4,'Copán','Where does the count begin?',
         'Three dated Lunar Series can yield a difference of 23 between group beginnings. The endpoints in that calculation are months 65 and 88.')
    table(181,['Record','Long Count','Age tested','C ordinal','Length'],
          [['Stela M','9.16.5.0.0','2','5','30'],
           ['Stela N','9.16.10.0.0','1','1','30'],
           ['Temple 11, panel 2','9.16.12.5.17','11','6','30']],
          [125,123,94,83,B-425],row=25)
    para(302,'The readings are conditional. N has a sign of invisibility. Treating it as one day is a test. Remove the ages and the two gaps are 1,801 and 827 days, about 61 and 28 moons. Subtract the changes in C to get 65 and 23 moons.',size=10.6,leading=14.8,end=345)
    section(378,'Two ordinary calendars fit the relative evidence')
    para(402,'Two phases of Villaseñor’s 53-moon calendar of 1,565 days fit the three ordinals, month lengths and day gaps. No warning rule is needed.',end=433)
    table(446,['Starting group','First five boundaries','From 65 through 88'],
          [['VI','0   6   12   18   23','65   71   76   82   88'],
           ['VII','0   6   12   17   23','65   70   76   82   88'],
           ['Dresden','0   6   12   17   23','65   71   76   82   88']],
          [120,181,B-301],row=25,shade=(3,))
    para(568,'Both phases reach month 23 after 679 days. One matches the later Dresden segment and the other matches the opening. Neither identifies a unique internal sequence.',size=10.6,leading=14.9,color=gray,end=602)
    band(615,106,'An older check  /  Stela A breaks both continuous calendars',
         'The two origins are 32 days later than 9.16.4.10.8. At Stela A both give the right age of 15 days but a fifth tying in a 30-day month. The text gives a sixth in 29 days. No unchanged 223-, 358- or 405-month Dresden prefix fits all four records in any phase. A separate warning list could still restart.')
    finish(4,'MONUMENTS.md   /   COPAN_PERIODS.md   /   results/five/period_cases.csv',
           ['Stela A · p. 86','UNAM · Villaseñor','Grube · Fig. 11e'])


def sky():
    page(5,'Lunar simulation','Two fives, 88 moons apart',
         'Start near 9.16.4.10.8 in November 755. At Copán the later two rows have five umbral opportunities each. The first row fails.')
    local={int(w['month']) for w in records('epoch_sky') if w['site']=='Copan' and w['above']=='1'}
    box(L,182,B,188,faint)
    for j,(a,caption) in enumerate([(70,'762–763'),(205,'772–774'),(293,'780–782')]):
        ms=[a+6*t for t in range(7)]
        strip(213+51*j,caption,ms,[int(m in local) for m in ms],True)
    label(L+14,357,'Years   central five       Filled   geometric opportunity       Double ring   neighbor tested',9.1,'sans',gray)
    para(394,'An opportunity requires the Moon above the geometric horizon at one of five samples. The pair survives 19 of 45 choices of rotation, sampling and horizon. None survives a minimum umbral magnitude of 0.25.',end=440)
    section(469,'Which month could separate the readings?')
    rows=records('epoch_sensitivity')
    base=[w for w in rows if w['site']=='Copan' and w['list']=='base55']
    for j,m in enumerate([106,194]):
        n=sum(int(w['at'+str(m)]) for w in base)
        y=497+j*26
        label(L,y,'Month '+str(m),10.9,'bold',ink)
        box(L+87,y-9,B-157,9,faint)
        box(L+87,y-9,(B-157)*n/45,9,rust if j==0 else green)
        label(R,y,str(n)+' / 45',10.7,'mono',ink,'r')
    para(551,'The 31 July 771 eclipse at 194 remains above the horizon in every test. Both repaired alternatives using 23 omit it. The reference and upper-totals list retain it. A local event alone cannot establish an earlier warning.',end=601)
    band(613,109,'A counterexample  /  The five-millennium lunar catalog',
         'Worldwide, the two exact runs starting at 76 and 211 occur at 120 origins. Two also have an eclipse at 23, overturning the apparent exclusion in 301–1900. Shift the origins by 223, 358 or 405 months and the exact pair recurs 62, 36 or zero times.')
    finish(5,'FIVE_LUNAR.md   /   results/five/epoch_sky.csv   /   results/five/catalog_returns.csv',
           ['Copán · Table 7','NASA · 701–800','NASA · exceptions'])


def solar():
    page(6,'Solar simulation','The starting year changes the lead',
         'Compare hits out of 127 solar opportunities in 1151–1500. Keep old tables active through month 405. Count each alerted month only once.')
    choices=records('forecasts')+records('epoch_scores')+records('handoff_scores')
    data={(w['list'],w['anchor'],w['rule']):w for w in choices if w['period']=='1151-1500'
          and w['target']=='solar_north' and w['retention']=='retain' and w['rule'] in ('223','358','405')}
    routes=['223','358','405']
    label(L,186,'REFERENCE',8.9,'mono',gray)
    for j,r in enumerate(routes):
        label(L+145+142*j,186,r+' moons',9.7,'bold',green)
    for i,year in enumerate(['755','926','1083','1116']):
        y=217+29*i
        label(L,y,'From '+year+(' *' if i<2 else ''),10.7,'bold',ink)
        counts=[int(data['base55',year,r]['hits']) for r in routes]
        for j,h in enumerate(counts):
            x=L+103+142*j
            box(x,y-8,82,8,faint)
            box(x,y-8,82*h/127,8,green if h==max(counts) else '#A5B7AD')
            label(x+110,y,h,10.4,'mono',ink,'r')
    para(331,'* Exploratory starts. The 755, 1083 and 1116 origins share one 405-month phase. The northern sites are Chichén Itzá, Uxmal, Tulum and Cozumel. We use S5 rotation and a 3° horizon.',size=10.1,leading=14.1,color=gray,end=368)
    section(392,'Matches / alerts for the four readings from 1116')
    values=[]
    for tag,name in [('base55','Reference'),('band5','Five swaps'),('band6','Six swaps'),('upper3','Upper totals')]:
        values.append([name]+['{hits} / {warnings}'.format(**data[tag,'1116',r]) for r in routes])
    table(408,['List of 55','223 moons','358 moons','405 moons'],values,[139,122,124,B-385],row=24)
    para(550,'With five or six swaps, 23 duplicates 246 from the preceding 223 table or 381 from the preceding 358 table. With 405 the same position contributes two hits in ten extra alerts. More coverage can come at a high cost.',end=598)
    band(612,110,'Why even 7,920 matches cannot establish a warning',
         'Force the two runs of five group starts in a 223-moon calendar of 6,586 days. With short groups of 148 days, 7,920 orders fit four Copán records. All reach 23 in 679 days. All miss day 1,919 at 65. They need 39 groups where Dresden has 38. Allow 147 days and 487,200 orders omit 23.')
    finish(6,'FIVES.md   /   results/five/forecasts.csv   /   results/five/marginal23.csv',
           ['NASA · solar','JPL Horizons','NASA · lunar'])


if __name__=='__main__':
    for draw in (intro,plate,madrid,stelae,sky,solar): draw()
    p.save()
    print('Wrote six pages to Five-Brief.pdf.')
