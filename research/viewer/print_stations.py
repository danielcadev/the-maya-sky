"""Optional authoring tool. Requires ReportLab and Liberation fonts on Linux."""
import csv
import os
from datetime import datetime, timezone
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'/'roles'
for tag,family,weight in [('body','Sans','Regular'),('bold','Sans','Bold'),
                          ('display','Serif','Regular'),('italic','Serif','Italic')]:
    face=Path('/usr/share/fonts')/('liberation-'+family.lower()+'-fonts')/('Liberation'+family+'-'+weight+'.ttf')
    pdfmetrics.registerFont(TTFont(tag,str(face)))
W,H=A4
os.environ.setdefault('SOURCE_DATE_EPOCH',str(int(datetime(2026,12,27,20,22,tzinfo=timezone.utc).timestamp())))
p=Canvas(str(ROOT/'Stations-Brief.pdf'),pagesize=A4,pageCompression=1,invariant=1)
p.setCreator('The Maya Sky')
p.setTitle('The Maya Sky | Fourteen stations in the Dresden Codex')
p.setAuthor('The Maya Sky')
p.setSubject('D53a, lunar evidence from Copán and solar restart comparisons')
L,R=45,W-45
B=R-L
ink='#10283F'
teal='#006F68'
slate='#425E6D'
pale='#E9F4F1'
wash='#F3F7F7'
mint='#9BE5D4'
gold='#FFD17C'
rule='#C2D4D5'
white='#FFFFFF'
ochre='#864000'
links={'D54 at SLUB':'https://digital.slub-dresden.de/id280742827/57',
       'D53 at SLUB':'https://digital.slub-dresden.de/id280742827/56',
       'Guthe, Table II':'https://www.gutenberg.org/files/42346/42346-h/42346-h.htm#table_2',
       'Justeson & Lowry':'https://doi.org/10.1126/sciadv.adt9039',
       '2026 erratum':'https://doi.org/10.1126/sciadv.aem8465',
       'Lunar links, Table 1':'https://revistas.unlp.edu.ar/cosmovisiones/article/download/16911/19149/90812#page=6',
       'NASA solar catalog':'https://eclipse.gsfc.nasa.gov/SEcat5/SEcatalog.html',
       'JPL Horizons':'https://ssd.jpl.nasa.gov/horizons/manual.html',
       'Poco Uinic':'https://mayadecipherment.com/2024/04/05/the-solar-eclipse-record-from-santa-elena-poco-uinic/',
       'Copán, Table 7':'https://camjol.info/index.php/CE/article/download/17083/20356#page=13',
       'NASA, 501–600':'https://eclipse.gsfc.nasa.gov/LEcat5/LE0501-0600.html',
       'Copán, Table 6':'https://camjol.info/index.php/CE/article/download/17083/20356#page=11',
       'NASA lunar catalog':'https://eclipse.gsfc.nasa.gov/LEcat5/LEcatalog.html'}


def data(name):
    with (OUT/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def rect(x,y,w,h,color):
    p.setFillColor(HexColor(color))
    p.rect(x,H-y-h,w,h,stroke=0,fill=1)


def line(x,y,x2,y2,color=rule,width=.7):
    p.setStrokeColor(HexColor(color))
    p.setLineWidth(width)
    p.line(x,H-y,x2,H-y2)


def dot(x,y,r,color):
    p.setFillColor(HexColor(color))
    p.circle(x,H-y,r,stroke=0,fill=1)


def put(x,y,s,size=11,font='body',color=ink,align='left'):
    s=str(s)
    p.setFillColor(HexColor(color))
    p.setFont(font,size)
    w=pdfmetrics.stringWidth(s,font,size)
    x=x-(w/2 if align=='middle' else w if align=='right' else 0)
    assert 0<=x and x+w<=W+1,(s,x+w)
    p.drawString(x,H-y,s)
    return w


def para(y,s,x=L,width=B,size=11,leading=15.2,font='body',color=ink,limit=None):
    lines=simpleSplit(s,font,size,width)
    for t in lines:
        assert pdfmetrics.stringWidth(t,font,size)<=width+.2
        put(x,y,t,size,font,color)
        y+=leading
    if limit:
        assert y-leading<limit,(s[:27],y-leading,limit)
    return y


def top(n,tag,title,summary):
    p.bookmarkPage('page'+str(n))
    p.addOutlineEntry(title,'page'+str(n))
    dot(L+10,37,10,teal)
    dot(L+14,34,8.7,white)
    dot(L+18,32,2.2,ochre)
    put(L+30,42,'The Maya Sky',16,'display')
    put(R,41,'DRESDEN CODEX     /     RESEARCH NOTE     '+str(n).zfill(2),8.3,'bold',slate,'right')
    line(L,58,R,58)
    put(L,88,tag.upper(),9.1,'bold',teal)
    width=put(L,128,title,30,'display')
    assert width<=B
    para(156,summary,size=12.1,leading=16.5,color=slate,limit=199)


def foot(n,names):
    line(L,775,R,775)
    x=L
    for s in names:
        width=put(x,795,s,9,'bold',teal)
        line(x,798,x+width,798,teal,.45)
        p.linkURL(links[s],(x,H-800,x+width,H-785),relative=0,thickness=0)
        x+=width+20
    assert x-20<R-45
    put(R,795,f'{n}  /  6',10,'bold',ink,'right')
    put(L,817,'27 DECEMBER 2026     ·     EXPLORATORY STUDY',8,'bold',slate)
    p.showPage()


def head(y,t):
    put(L,y,t,18,'display')


def callout(y,height,title,body):
    rect(L,y,B,height,pale)
    rect(L,y,3.4,height,teal)
    put(L+15,y+22,title,11.7,'bold',teal)
    para(y+42,body,L+15,B-32,size=10.7,leading=14.2,limit=y+height-5)


def chart_header(y,names,xs):
    rect(L,y,B,24,ink)
    for i,(label,x) in enumerate(zip(names,xs)):
        put(x,y+16,label,9.1,'bold',white,'middle' if i else 'left')


def chart_row(y,values,xs,shaded=False,hi=False,height=24):
    if hi or shaded:
        rect(L,y,B,height,pale if hi else wash)
    for i,(label,x) in enumerate(zip(values,xs)):
        put(x,y+height/2+3.6,label,10.3,'bold' if i==0 or hi else 'body',teal if hi else ink,
            'middle' if i else 'left')


def page1():
    top(1,'D53a   /   Reading a number',
        'Was month 23 a warning?',
        'In the Dresden Codex, the fourth column counts 23 lunations. Its neighbors support 679 days. Whether the date served as an eclipse warning remains uncertain.')
    rect(L,210,B,176,ink)
    for x,value,label,number in [(L+115,14,'Transcribed count','674 days'),(R-115,19,'Restored count','679 days')]:
        put(x,232,label,10,'bold',mint if value==19 else white,'middle')
        dot(x,253,3.5,white)
        for j in range(3):
            rect(x-22,271+6*j,44,4,white)
        for i in range(4):
            dot(x-15+10*i,306,3.3,white)
        for j in range(value//5):
            rect(x-22,314+6*j,44,4,gold if j==2 else white)
        put(x,366,number,21,'display',white,'middle')
    for t,y in [('× 360',257),('× 20',282),('× 1',321)]:
        put(W/2,y,t,10,'bold',mint,'middle')
    put(W/2,363,'+ 5',15,'bold',gold,'middle')
    para(403,'Schematic numerals. One dot means one. A bar means five. The gold bar is the proposed repair.',size=9.3,color=slate)
    head(443,'Read from both sides')
    para(465,'Find the first column after picture 1 on D53a. Its lower interval is 177 days. Both 502 + 177 and 856 − 177 give 679. Guthe proposed the missing bar in 1921.',limit=509)
    head(545,'Two names on the same page')
    para(567,'Month 23 starts on 1 Cimi. Month 241 below it starts on 4 Kan. The day names permit a separation of 198 days plus whole turns of 260. The nearest such interval to 37 mean half eclipse years is 6,438 days.',limit=615)
    put(L,645,'6,438 − 37 × 173.30906 = 25.56478 days',21,'display',teal)
    callout(666,88,'The difference exceeds a 23.55-day window.',
            'With one common rule for the first day, both positions cannot be warnings. The conclusion requires the assumed nodal spacing and width. It does not require a starting year, an eclipse catalog or the repaired number.')
    foot(1,['D53 at SLUB','Guthe, Table II','Justeson & Lowry'])


def page2():
    top(2,'Fourteen positions   /   Reading the whole table',
        'Which stations change the result?',
        'Justeson and Lowry assign warnings to 55 of 69 positions. Each pair below shows the extra local solar hits from adding one position, first from 1083 and then from 1116.')
    xs=[L+9,L+85,L+162,L+232,L+302,L+378,L+459]
    chart_header(204,['Month','Page','Partner','Fits of 3','+223','+358','+405'],xs)
    table=data('station_index')
    assert len(table)==14
    for i,w in enumerate(table):
        m=int(w['month'])
        pair=lambda step:' / '.join(w[f'gain_{step}_{yr}'] for yr in (1083,1116))
        chart_row(228+i*21.5,[str(m),'D'+w['page'],w['linear88'] or '—',w['restored_unrestricted_of3'],
                         pair(223),pair(358),pair(405)],xs,i%2==1,m in (23,200,381),21.5)
    line(L,529,R,529)
    para(547,'Partner gives the other position 88 lunations away. Fits counts how many of three compatible selections include that month. Each addition costs 19–20, 12–13 or 10–11 extra warning months, respectively.',size=9.6,leading=13.2,color=slate,limit=581)
    head(607,'What the three readings assume')
    para(629,'Restore the incomplete names in columns 18 and 19 from the neighboring counts. Of the three sets of 55 that fit the calendar, only the reference keeps every run at six or seven positions. Both alternatives permit five and include month 23.',limit=672)
    callout(676,84,'Which positions merit closer inspection?',
            'Figure 7 admits 158, 293 and 381 after one repetition, then 23, 111 and 246 after two. This depends on the day count. Month 200 adds local coverage under 358 independently of the 23 and 381 overlap.')
    foot(2,['Lunar links, Table 1','Justeson & Lowry','2026 erratum'])


def page3():
    top(3,'Solar comparison   /   1151–1500',
        '358 leads the three fixed schedules',
        'The target is 127 solar eclipses with geometric overlap at one or more of four northern sites. The older table stays active until month 405. Each warning month counts once.')
    scores={ (w['anchor'],w['model']):w for w in data('scores') if w['period']=='1151-1500'
            and w['lifetime']=='retain' and w['selection']=='base55' and w['target']=='north'}
    for j,year in enumerate(('1083','1116')):
        y=215+124*j
        put(L,y,'Start in '+year,11.2,'bold')
        put(R-112,y,'Hits / warnings',9.1,'bold',slate,'middle')
        put(R-3,y,'Per 100',9.1,'bold',slate,'right')
        for i,name in enumerate(('223','358','405')):
            w=scores[year,name]
            v=y+22+24*i
            color=teal if name=='358' else '#55758B'
            put(L+2,v+4,name,11,'bold',color)
            rect(L+40,v-5,270,9,'#E1ECED')
            rect(L+40,v-5,270*int(w['hits'])/127,9,color)
            put(R-113,v+4,w['hits']+' / '+w['alerts'],11,'bold',color,'middle')
            put(R-3,v+4,format(float(w['hits_per_100']),'.2f'),10.5,'body',color,'right')
        line(L,y+88,R,y+88)
    para(446,'Bar length measures hits out of 127. Sites are Chichén Itzá, Uxmal, Tulum and Cozumel. The solar center must be at least 3° above a flat horizon. The calculation uses DE441 and S5 rotation.',size=9.6,leading=13,color=slate,limit=478)
    head(511,'One eclipse can have two issuers')
    put(L,544,'358 + 23 = 381',22,'display',teal)
    put(L+254,544,'223 + 23 = 246',22,'display',teal)
    para(570,'With 358 from 1116, 7 March 1494 is the only extra hit for month 23. The older list can issue it at 381. Starting in 1043 instead, all three rules reach the eclipse on 10 September 1048 at month 65 if that position is active.',limit=618)
    callout(640,104,'The advantage survives 16,384 shared additions at both starts.',
            'Fixed 358 gains more hits and more hits per warning in every comparison. This additive test retains all 55. A mixture of 358 and 223 is competitive. Recalculating 55 positions from all 405 months also reaches 122 or 123 hits. These counts alone cannot tell us which procedure was used.')
    foot(3,['NASA solar catalog','JPL Horizons','Poco Uinic'])


def capacity_page():
    top(4,'A test without prescribing 55   /   D53a and D54a',
        'Which positions can coexist?',
        'The edited first names divide the fourteen connectors into two groups. Under one fixed window no position in the first group can be active with any in the second.')
    for row,(side,months,shade,fg) in enumerate([
        ('Earlier',[17,23,111,152,158,246,287,293,381],teal,white),
        ('Later',[65,71,200,206,335],pale,ink)]):
        y=208+row*39
        put(L,y+21,side,10.5,'bold')
        for i,m in enumerate(months):
            x=L+67+i*49
            rect(x,y,45,32,shade)
            put(x+22.5,y+20,m,11.5,'bold',fg,'middle')
    para(301,'Every one of the 45 cross-group gaps exceeds 25.55 days. Leaving 65 and 111 unresolved still excludes all 32 pairs among the other eight and four. This test uses no eclipse dates.',size=9.8,leading=13.5,color=slate,limit=339)
    head(364,'What would an alert in 1048 imply?')
    para(387,'If month 65 from 1043 issued that alert, the same window could not include month 23. With the correction to 6 Cimi at 65, the two day names need a span of 26.83658 days. That exceeds 23.55 even with two days of flexibility. A change of template would reopen the question.',limit=443)
    head(483,'Let the list length change')
    para(504,'With two restored names, a window of 23.55 days fits at most 55 positions. Allowing shorter lists changes which rule can lead. Each entry gives hits / warnings.',size=10.3,leading=14,limit=544)
    xs=[L+9,L+235,L+342,L+451]
    chart_header(558,['List and start','223','358','405'],xs)
    for i,(j,year,n) in enumerate([(80,1083,55),(164,1083,50),(151,1116,45)]):
        row,=[w for w in data('capacity_forecasts') if w['reading']=='bridge' and w['width']=='23.55'
              and w['spacing']=='173.30906' and w['anchor']==str(year) and w['id']==str(j)]
        assert int(row['positions'])==n
        score=[row['hits'+r]+' / '+row['warnings'+r] for r in ('223','358','405')]
        chart_row(582+23*i,[f'{n} positions from {year}',*score],xs,shaded=i%2==0,height=23)
    callout(672,86,'How stable is the advantage of 358?',
            'It leads in hits and rate from both starts for all 36 lists of 53 to 55 positions under the two repairs. The two shorter examples were selected to show reversals. One extra hit for 405 is weak historical evidence.')
    foot(4,['D53 at SLUB','D54 at SLUB','Guthe, Table II'])


def page4():
    top(5,'Copán   /   A lunar counterexample',
        'A test case for the five substitutions',
        'Two overlapping series in Iwaniszewski’s grouped dates point to 25 June 503. This modern reconstruction tests lunar timing at Copán.')
    head(225,'The first position of each group')
    put(L,247,'Five substitutions  ·  36 of 36 lunar opportunities  ·  9 of 9 group starts',10.5,'bold',teal)
    early=data('case503_dates')
    positions=[int(w['lag']) for w in early if w['band5_head']=='1' and 0<int(w['lag'])<=405 and w['local']=='1']
    assert positions==[23,76,117,158,211,246,293,340,381]
    for i,m in enumerate(positions):
        x=L+i*(B+4)/9
        rect(x,262,(B+4)/9-4,33,teal if m in (23,158,246,293,381) else pale)
        put(x+((B+4)/9-4)/2,283,m,12,'bold',white if m in (23,158,246,293,381) else ink,'middle')
    para(313,'Dark cells mark the five added positions. The reading removes 106, 194, 241, 329 and 376. The reference covers 31 events. A sixth substitution keeps all 36 but loses one group start.',size=10.1,leading=13.7,color=slate,limit=353)
    head(382,'The relative days fit. The fixed names fail.')
    para(405,'At month 23 the eclipse falls on 3 May 505 locally, 678 days after the base. The nominal count is 679. All 36 local dates fall between two days early and the computed day. None matches its fixed three-day name series under any of the three calendar correlations tested.',limit=472)
    head(508,'Repeat the test in other centuries')
    xs=[L+10,L+203,L+290,L+370,L+456]
    chart_header(527,['Complete windows','Starts','Reference','Swap five','Swap six'],xs)
    chart_row(551,['301–May 802','430','0','1','0'],xs,hi=True)
    chart_row(575,['803–1900','1,018','2','0','0'],xs,shaded=True)
    para(618,'A success requires every local umbral event to be covered and each of nine group starts to have a local event. The stronger joint criterion was devised after seeing 503.',size=9.8,leading=13.5,color=slate,limit=651)
    callout(667,86,'The early example does not recur with this reading.',
            'The later successes use the reference 55. The two starts in 1186 and 1240 are separated by 669 lunations, exactly three cycles of 223. Shared astronomical cycles make apparent repetitions dependent.')
    foot(5,['Copán, Table 7','NASA, 501–600','Poco Uinic'])


def page5():
    top(6,'Copán   /   The choice of starting date',
        'Does the lunar evidence favor 223?',
        'From the first date of a published modern example, 223 covers nearly every local lunar eclipse in the later period. A change of starting date can reverse the ranking.')
    head(225,'Use the same months for every rule')
    xs=[L+10,L+248,L+346,L+447]
    chart_header(245,['Test, 601 to May 802','223','358','405'],xs)
    for i,row in enumerate([
        ['301  ·  Lunar, 179 events','178 / 347','114 / 341','1 / 337'],
        ['301  ·  Solar, 71 events','20 / 347','63 / 341','35 / 337'],
        ['301  ·  Table 7, 56 dates','56 / 347','14 / 341','0 / 337'],
        ['503  ·  Lunar, 179 events','177 / 347','144 / 341','79 / 338'],
        ['503  ·  Lunar, swap five','170 / 335','159 / 334','97 / 339']]):
        chart_row(269+25*i,row,xs,shaded=i%2==1,hi=i==0,height=25)
    para(414,'Each entry gives hits / distinct warnings. The first four rows use the reference 55. The 56 printed representatives are a subset of 179 lunar events. The 301 origin is a modern choice.',size=9.8,leading=13.5,color=slate,limit=455)
    head(485,'The missing event at month 65')
    para(508,'From May 301, only month 65 can recover the missing lunar eclipse of 29 May 793 under 223. This costs eleven extra warnings. Another 23 months lead to 8 April 795. The split into 1,920 and 679 days occurs fourteen times in 269 local 88-month links.',limit=564)
    head(598,'Vary the origin while holding the rule fixed')
    para(621,'With the reference 55 and 250 earlier lunar starts, 223 beats 358 on hits at 109 starts. Fixed 358 leads at 140. There is one tie. Neither the first modern example nor the 503 reconstruction supplies a historical date for the Dresden table.',limit=672)
    callout(675,85,'What would change the conclusion?',
            'A dated advance instruction tied to a column, or evidence about which member of a run a scribe selected, could discriminate between these readings. A simulated opportunity cannot establish a warning.')
    foot(6,['Copán, Table 6','Copán, Table 7','NASA lunar catalog'])


if __name__=='__main__':
    for page in (page1,page2,page3,capacity_page,page4,page5):
        page()
    p.save()
