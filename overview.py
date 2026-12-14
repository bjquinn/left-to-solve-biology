from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
root=Path(__file__).resolve().parent
import sys
dest=Path(sys.argv[1]) if len(sys.argv)>1 else root/'DNA-in-one-page.pdf'
dest.parent.mkdir(exist_ok=True,parents=True)
c=Canvas(str(dest),pagesize=(612,792),invariant=1)
c.setTitle('How often must a DNA index change its pick?')
c.setAuthor('Austin Quinn')
c.setSubject('Primary author Austin Quinn. Secondary contributor BJ Quinn.')
ink='#123449'
green='#006D63'
muted='#425E6B'
ash='#F0F4F5'
rose='#A13722'
def rect(x,y,w,h,col,r=0):
    c.setFillColor(HexColor(col))
    c.roundRect(x,792-y-h,w,h,r,fill=1,stroke=0)
def label(x,y,s,size=11,colour=ink,f='Helvetica',limit=530):
    if stringWidth(s,f,size)>limit:raise ValueError((s,stringWidth(s,f,size)))
    c.setFillColor(HexColor(colour))
    c.setFont(f,size)
    c.drawString(x,792-y,s)
def paragraph(y,lines):
    for i,s in enumerate(lines):label(42,y+i*15,s,10.8,muted)
def head(y,s):label(42,y,s,15,ink,'Helvetica-Bold')
def tag(x,y,s,col=green):label(x,y,s,9.4,col,'Helvetica-Bold')
import json

# Recheck the example with the same tables as the exhaustive count.
first='CCAACTAAGTACGCAA'
second=first[:6]+'T'+first[7:]
def picks(s):
    assert len(s)==16 and min(s)=='A'
    m=int(''.join('1' if x!='A' else '0' for x in s),2)
    return ((root/'seed-8-9.bin').read_bytes()[m],
            (root/'stability/8-fragment.bin').read_bytes()[2*65536+m])
assert picks(first)==(0,7) and picks(second)==(7,7)
assert first[7:]==second[7:]=='AGTACGCAA'
stats={(r['name'],r['kind']):r for r in json.loads((root/'stability/census.json').read_bytes()) if r['orientation']=='reference'}
assert sum(stats[key,'seed']['substitutions'] for key in ('ce11','dm6'))==728578275
for key,expected in [('ce11','0.02309%'),('dm6','0.03725%')]:
    a,b=stats[key,'seed'],stats[key,'fragment']
    assert f"{1-b['missing']/a['missing']:.5%}"==expected
    assert a['direct']/a['missing']>.95
bound=4+2*((4**17-4)//17)
assert bound==2021161084 and bound+6==2021161090
assert bound+1+2**6+3**6-(2**4-2**3)-2*(3**4-3**3)==2021161762
rect(0,0,612,7,green)
tag(42,36,'DNA INDEXING     /     RESEARCH NOTE')
tag(365,36,'14 DEC 2026     /     REVIEW PENDING',muted)
label(42,74,'How often must a DNA index change its pick?',23.5,ink,'Helvetica-Bold')
paragraph(101,[
'Imagine bookmarking short pieces of DNA so a computer can find them later. As a reading window',
'slides one letter at a time, the bookmark can stay put or move forward. Fewer moves mean fewer',
'positions to store. How few can any rule manage?'])
head(169,'A target that no rule can reach')
paragraph(191,[
'Pick one letter out of 16. To count how often the pick moves, try every possible sequence of 17',
'letters. Each sequence shows the window before and after one slide. There are 17,179,869,184 trials.'])
rect(42,223,528,75,ash,6)
for i,(title,number,col) in enumerate([('Predicted minimum','2,021,161,084',muted),('At least this many','2,021,161,090',rose),('Our rule achieves','2,021,161,762',green)]):
    x=55+176*i
    if i:rect(x-13,237,1,46,'#CCDDE0')
    label(x,247,title,10.5,col,'Helvetica-Bold',150)
    label(x,275,number,18,ink,'Helvetica-Bold',150)
paragraph(321,[
'The four DNA letters form six different pairs. For each pair, our computer-checked argument forces',
'at least one extra move. This rules out the predicted minimum and leaves a gap of 672 moves',
'between our lower bound and a rule we can build. The exact minimum is still unknown.'])
head(389,'Can a bookmark survive a changed letter?')
paragraph(411,[
'Now pick a nine-letter fragment from a 16-letter window. Two rules tie for the fewest moves on',
'uniformly random DNA. When letter 7 changes from A to T here, only one keeps the same bookmark.'])
rect(42,442,528,122,'#F2F7F6',6)
tag(124,465,'ORIGINAL RULE')
tag(357,465,'RULE FOR STABILITY')
for i,(s,strlabel) in enumerate([(first,'Before'),(second,'After')]):
    y=490+i*26
    label(54,y,strlabel,10,ink,'Helvetica-Bold',60)
    for j,start in enumerate(picks(s)):
        x=124+j*233
        step=12
        rect(x+step*start-2,y-13,step*9,18,'#BBE3D9',2)
        for k,letter in enumerate(s):
            tx=x+step*k
            label(tx,y,letter,13,rose if k==6 else ink,'Courier-Bold',11)
            if k==6:rect(tx,y+2,8,1.25,rose)
label(124,546,'Start moves from 1 to 8',10.4,muted,'Helvetica-Bold',195)
label(357,546,'Start stays at 8',10.4,green,'Helvetica-Bold',190)
head(595,'What changed in two real DNA files?')
paragraph(617,[
'We tried 728,578,275 one-letter changes, one at a time, on roundworm and fruit fly reference DNA.',
'We counted lost bookmarks by position and text. Losses fell by 0.02309% in roundworm and',
'0.03725% in fruit fly. More than 95% of the original losses came from edits inside the stored text,',
'where the old bookmark must be lost. These small gains tell us little about search speed or accuracy.'])
rect(42,701,528,1,'#CCDDE0')
def link(x,y,s,url):
    label(x,y,s,10,green,'Helvetica-Bold')
    w=stringWidth(s,'Helvetica-Bold',10)
    c.linkURL(url,(x,792-y-3,x+w,792-y+11),relative=0,thickness=0)
repo='https://github.com/bjquinn/left-to-solve-biology/'
link(42,724,'Paper and code',repo+'tree/research/dna-forward-sampling')
link(199,724,'Original conjecture by Kille et al.','https://doi.org/10.1093/bioinformatics/btae736')
link(443,724,'Counts and methods',repo+'blob/24ee809fbb3f0e7099159a22c4078ec23e6a1c8f/stability/Census.md')
label(42,749,'Austin Quinn  /  Primary author      ·      BJ Quinn  /  Secondary contributor',10,ink,'Helvetica-Bold')
label(42,765,'OpenAI Codex assisted with research, code, checks and writing. Peer review is pending.',9,muted)
c.showPage()
c.save()
