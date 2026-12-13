"""Typeset the note with ReportLab and DejaVu Sans/Serif. Pass a font directory if needed."""
from pathlib import Path
import sys
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph

fonts = Path(sys.argv[1]) if len(sys.argv)>1 else Path("C:/Windows/Fonts")
for short,long in [("Book","DejaVuSerif"),("Sans","DejaVuSans")]:
    for extra in ("","-Bold"):
        pdfmetrics.registerFont(TTFont(short+extra,str(fonts/(long+extra+".ttf"))))
    pdfmetrics.registerFontFamily(short,normal=short,bold=short+"-Bold")
out = sys.argv[2] if len(sys.argv)>2 else "Reverse-Complements.pdf"
c = canvas.Canvas(out,pagesize=(612,792),invariant=1)
c.setTitle("The cost of reverse-complement symmetry at odd lengths")
c.setAuthor("Austin Quinn")
c.setSubject("Primary author Austin Quinn. Secondary contributor BJ Quinn.")
ink = "#142F43"
teal = "#006761"
mute = "#485F6E"
light = "#EEF6F5"
gold = "#A54B21"
L = 54
W = 504
y = 0
page = 0
def label(x,t,text,font="Sans",size=9,color=ink,right=False):
    c.setFont(font,size)
    c.setFillColor(HexColor(color))
    if right:
        c.drawRightString(x,t,text)
    else:
        c.drawString(x,t,text)

def line(t):
    c.setStrokeColor(HexColor("#A8C6C4"))
    c.setLineWidth(.65)
    c.line(L,t,L+W,t)

def start(tag,title):
    global page,y
    page += 1
    label(L,749,"REVERSE COMPLEMENTS", "Sans-Bold",8.8,teal)
    label(L+W,749,"Austin Quinn  ·  Primary author      /      BJ Quinn  ·  Secondary contributor","Sans",8.8,mute,True)
    line(737)
    label(L,708,tag,"Sans-Bold",10,teal)
    y = 697
    if title:
        p(title,19,24,"Sans-Bold",ink,12)

def finish():
    print("Page",page,"last baseline region",round(y,1))
    assert y >= 57
    line(46)
    label(L,28,"WORKING PAPER    /    13 DECEMBER 2026    /    VERSION 1.1","Sans-Bold",8,mute)
    label(558,27,str(page).zfill(2)+"   /   08","Sans-Bold",9,teal,True)
    c.showPage()

def p(txt,size=10.4,lead=15.6,font="Book",color=ink,gap=8,center=False):
    global y
    st=ParagraphStyle("body",fontName=font,fontSize=size,leading=lead,
                      textColor=HexColor(color),alignment=int(center))
    para=Paragraph(txt,st)
    _,h=para.wrap(W,800)
    para.drawOn(c,L,y-h)
    y-=h+gap

def head(t):
    global y
    y-=4
    p(t,11.5,15,"Sans-Bold",teal,5)

def eq(t):
    p(t,11.3,17.4,"Book",teal,8,True)

def note(t):
    p(t,9,12.8,"Sans",mute,8)

def table(headers,rows,cols,size=9.4,height=22):
    global y
    for i,row in enumerate([headers]+rows):
        c.setFillColor(HexColor(ink if i==0 else light if i%2 else "#FAFBFB"))
        c.rect(L,y-height,W,height,stroke=0,fill=1)
        for j,(x,t) in enumerate(zip(cols,row)):
            font = "Sans-Bold" if i==0 or not j else "Sans"
            color = "#FFFFFF" if not i else teal if not j else ink
            label(L+x,y-height/2-size*.33,str(t),font,size,color,j>0)
            width=pdfmetrics.stringWidth(str(t),font,size)
            if j>0:
                assert width+6 < x-(cols[j-1] if j>1 else 100),(row,t,width)
        y-=height
    y-=10

def link(url,t):
    return f'<link color="{teal}" href="{url}"><u>{t}</u></link>'


start("01     MAIN RESULT","")
p("The cost of reverse-complement<br/>symmetry at odd lengths",23,28,"Sans-Bold",ink,10)
p("A sharp answer for triples and a lower bound for every odd length",11.6,16.2,"Sans",teal,14)
p("Choose a collection of words that every sufficiently long string must contain. If a word is chosen, require its reverse complement to be chosen too. On DNA, for example, choosing AAC also chooses GTT. How small can the collection be?")
p("<b>At length three, the exact answer is 30 of the 64 DNA words.</b> We give a construction for every alphabet with complementary pairs. It also gives a hit in every 11-letter DNA string. The best possible guarantee with 30 words is exactly 11 letters.")
head("Theorem 1    /    Lower bound")
p("Let q = 2h be the alphabet size, with a fixed-point-free complement. For odd n ≥ 3 let τ(q,n) denote the minimum symmetric decycling size and N(q,n) the number of rotation classes of length n. For each proper positive divisor g of n write r = n/g. Then")
eq("τ(q,n) ≥ N(q,n) + ∑<sub>g|n, g&lt;n</sub> q<super>(g−1)/2</super> h [φ(r) + h − 1].")
p("Here φ is Euler’s totient function. The complement swaps the letters of h disjoint pairs. The bound is exact for n = 3. At odd prime n the extra term is h(n − 1) + h(h − 1). We also give exact binary answers at lengths five and seven, and finite-window bounds.")
table(["DNA length","Ordinary minimum","Extra required","Symmetric lower limit"],[
    ["3","24","6","30  (exact)"],["9","29,144","38","29,182"],
    ["17","1,010,580,544","34","1,010,580,578"],["27","667,199,944,815,064","1,630","667,199,944,816,694"]],[9,221,333,494],9.2)
head("Reading the counts")
p("For 17-letter DNA words at least 34 selections beyond the ordinary minimum are necessary. The first 32 come from two fixed states on a rotation cycle. The last two require considering several cycles together.")
note("We build on the symmetric decycling question of Marçais, Elder and Kingsford [1] and the parity theorem of Babanskyy [2]. The general odd-length optimum remains open here. The counts concern abstract strings. We make no performance or priority claim." )
finish()

start("02     ROTATION CLASSES","Counting the fixed states")
p("Represent each n-letter word by an edge from its first n − 1 letters to its last n − 1 letters. A walk spells overlapping words. Deleting selected edges must leave no directed cycle, equivalently some finite bound on the length of every remaining walk. This is the usual decycling problem on n-letter vertices written one order lower.")
p("Write ρ for reversing and complementing. It reverses edges. A state u is fixed when ρ(u) = u. If the selected set is symmetric, every positive-length path between fixed states contains a selected edge. Otherwise the path followed by its reverse complement gives a surviving closed walk [2]. Call a selected edge a hit.")
p("Rotations partition the n-words into directed cycles, each requiring at least one hit. Their count by averaging the number of words fixed by each rotation is")
eq("N(q,n) = (1/n) ∑<sub>j=0</sub><super>n−1</super> q<super>gcd(j,n)</super>.")
head("At most two fixed states on a rotation cycle")
p("Index letters by residues modulo n. A fixed state corresponds to omitting a position i so the letters at i + t and i − t are complementary for all nonzero t. Assign distinct nonzero real weights to letters, opposite on complementary pairs. Write x<sub>j</sub> for the weights and S for their sum. At every such i we have x<sub>i</sub> = S ≠ 0.")
p("Let z be a primitive nth root of unity, F = ∑ x<sub>j</sub> z<super>j</super> and G its complex conjugate. Pairing the terms at equal distances from i gives")
eq("G (z<super>i</super>)<super>2</super> − 2S z<super>i</super> + F = 0.")
p("This nonzero polynomial has at most two roots. Also, a shorter period would repeat each fixed position at least three times since n is odd. A word with a fixed position is therefore primitive.")
head("Pairs at separation d")
p("Fix holes 0,d with 1 ≤ d ≤ (n − 1)/2. Put g = gcd(n,d). On the multiples of g, step by d. The letters must be a,a,A,a,A,...,A, with A the complement of a. Indeed the first two agree, and reflection in each hole determines the other letters in turn. This list satisfies both reflections. Elsewhere the two reflections compose to a shift by 2d, so each remaining residue modulo g is constant and opposite residues are complementary.")
p("There are q<super>(g+1)/2</super> choices. Each rotation class occurs once, since the shorter directed spacing between its two holes specifies the origin. Both arcs need hits. Grouping the separations by g gives φ(n/g)/2 choices per g, proving the first extra term in Theorem 1.")
finish()
start("03     TWO COMPLEMENTARY PAIRS","Why an extra pair of hits is needed")
p("In the remaining directed acyclic graph let D(v) be the longest walk ending at v. The integer R(v) = D(v) − D(ρ(v)) is zero on fixed states. On every surviving edge it increases by at least two because the reflected edge also survives.")
head("An order within each arc")
p("Start and end an arc at fixed states, with none in its interior. A cycle with just one fixed state is one such arc. If it has only one hit, all interior states before that edge have strictly increasing positive ranks. All interior states after it have strictly increasing negative ranks. In the order that lists positives first and then negatives, each in increasing order, the interior states therefore increase strictly throughout. Use &lt; for this comparison of states. This argument uses one common order across all arcs.")
head("Four chains contradict this order")
p("Use two distinct complementary pairs a,A and b,B. Write n = 2m + 1. With exponents indicating repetition, use the following words, indexed from position zero.")
eq("P<sub>i</sub> = b<super>i</super> a<super>m−i</super> A<super>m−i</super> B<super>i</super> b      (0 ≤ i &lt; m)")
eq("Q<sub>i</sub> = A<super>m−i</super> B<super>i</super> b<super>i</super> a<super>m−i+1</super>      (1 ≤ i &lt; m)")
p("The initial state of each word is fixed. It is the only one. Replacing letters by pair identities gives a circle of two nonempty runs. Each fixed hole would give a reflection of this circle. Two different holes give a nontrivial rotational symmetry, impossible with just one transition in each direction.")
p("Let V(X,j) be the first 2m letters of the left rotation of X by j positions. Read the following intervals of states in increasing j, including both ends.")
eq("P<sub>i</sub>     max(1,i) ≤ j ≤ 2m − i       •       Q<sub>i</sub>     m − i + 1 ≤ j ≤ m + i + 1")
p("All indices are internal. Take P<sub>0</sub> and then Q<sub>i</sub>, P<sub>i</sub> for increasing i. The last state of P<sub>i−1</sub> and first of Q<sub>i</sub> are both B<super>i−1</super>b<super>i</super>a<super>m−i+1</super>A<super>m−i</super>. The next join is a<super>m−i</super>A<super>m−i</super>B<super>i</super>b<super>i</super>. Thus if each arc had just one hit we would obtain")
eq("a<super>m−1</super>A<super>m</super>b   &lt;   B<super>m−1</super>b<super>m</super>a.")
p("The last state is the first under the substitution (a,b) → (B,a), with complements carried along. Four iterations return to the start. A strict cycle is impossible. Hence some class needs an extra hit. Its reverse complement needs one too. The two classes differ, since odd length precludes balanced counts in every complementary pair.")
finish()

start("04     COUNTING WITHOUT OVERLAP","Repeating the obstruction at each divisor")
p("Fix a proper divisor g of n. Apply the preceding argument at the odd length r = n/g. For each data letter x write Hx in its place, with H any fixed reverse-complement palindrome of length g − 1. There are q<super>(g−1)/2</super> choices for H, including the empty string at g = 1.")
head("The same chain works on expanded words")
p("The length-(r − 1) state u maps to the expansion of u followed by H. Thus equal states still agree, fixed states stay fixed and each old step becomes g steps. Between successive fixed positions every interior comparison from page 3 is preserved if the expanded class has a single hit.")
p("In the expanded circle exactly one residue modulo g varies. Reflection through a fixed hole must preserve that residue. Otherwise the varying column would be reflected onto a constant column. It would miss the hole, so every one of its letters would have to be the same. Since g is odd, only the hole residue does so. The hole must therefore omit a data symbol. Restriction to data now gives the original unique fixed hole.")
head("Recovering the choices")
p("Put the unique fixed hole at zero. Positions 1 through g − 1 spell H, and multiples of g identify the original two letter pairs. The same statements hold after reverse complementation since ρ(H) = H. It remains to show that two different spacings g and f cannot describe the same word.")
p("If neither divides the other, positions g and −g are in nonzero residues modulo f. Shifting each by f preserves its letter. But g + f and −g + f lie in the same nonzero residue modulo g and have equal letters. This would make the complementary letters at g and −g equal.")
p("If f = gk with k &gt; 1, take the data word of length r. Every nonzero residue modulo k would have to be constant. Here k divides r and k ≤ r/3. In the data word read after the fixed hole the first and second halves use disjoint letter sets, by the forms of P and Q. The same property holds on reversing and complementing. Positions 1 and r − k + 1 are in different halves but have residue 1 modulo k. This is impossible. Interchanging g and f covers the other case.")
p("Each filler and each unordered pair of complementary pairs therefore forces two extra hits in its own classes. These classes have only one fixed state, so none was counted on page 2. There are h(h − 1)/2 choices of pairs. Adding these contributions proves Theorem 1.")
finish()

start("05     EXACT SOLUTION FOR TRIPLES","A construction for every alphabet")
p("<b>Theorem 2.</b> For q = 2h, the smallest reverse-complement-invariant decycling set of triples has size")
eq("τ(q,3) = (q<super>3</super> + 2q)/3 + q + h(h − 1).")
p("The first term counts ordinary rotation classes. Theorem 1 supplies the lower bound. For the construction number the pairs 1 through h, with smaller index taking precedence. Give one letter of each pair sign +1 and its mate sign −1. Set M<sub>i</sub> = 3(h − i) + 2.")
head("Assigning a rank to a two-letter state")
p("For a state xy from the same pair i, give rank zero if x and y differ and sign(x) M<sub>i</sub> if they agree. For different pairs, let z be the letter from the pair i taking precedence. Give xy rank sign(z) M<sub>i</sub> plus 1 if z is first, or minus 1 if z is second.")
p("Select xyz when the rank of xy is at least the rank of yz. The rank negates under reverse complementation of a state, so this test is symmetric. Every remaining step strictly increases the rank. At most 6h − 3 different ranks occur, since the last pair can supply only zero and ±2. Hence every run of 3q − 3 successive triples has a hit.")
head("Counting the hits")
p("<b>One pair.</b> Constants contribute one hit each. Each nonconstant class on a single pair has ranks 0,0 and a nonzero rank in some cyclic order, so it contributes two. This accounts for q extra hits.")
p("<b>A unique letter from the leading pair.</b> The two states containing this letter have ranks of the form sM − 1, sM + 1 in cyclic order, with s its sign. The third state has smaller absolute rank than either. Exactly one step fails to increase.")
p("<b>Two letters from the leading pair.</b> When equal they give the consecutive ranks sM − 1, sM, sM + 1 and one hit. When opposite they give sM − 1, 0, −sM + 1. There are two hits precisely when s = +1. For each choice of leading and later pair, each of the two later letters gives one such class with an extra hit. This adds h(h − 1) and proves the formula.")
head("DNA example")
p("Order the pairs (A,T), (C,G), giving A and C positive signs. The two states AT and TA have rank zero, AA has rank 5, and AC has rank 6. The rule hits 30 triples, or 15 reverse-complement pairs. Page 6 proves its length guarantee is sharp on DNA.")
finish()
start("06     ALL WINDOW WIDTHS FOR DNA TRIPLES","How many triples buy a given guarantee?")
p("A (w,n) universal hitting set intersects every string of length n + w − 1 at some length-n substring. Equivalently there is no remaining walk of w edges. The following counts include both orientations. For triples there are no self-reverse-complementary words.")
table(["Starts w","String length","Minimum size","One optimal set in hex"],[
    ["1","3","64","ffffffffffffffff"],
    ["2","4","52","fffffcff4cff4cff"],
    ["3 or 4","5 or 6","38","ccffccff00ff00dd"],
    ["5 or 6","7 or 8","34","ccff44fe006e00ff"],
    ["7 or 8","9 or 10","32","ccfe44fe002e00ff"],
    ["9 or more","11 or more","30","cfff444440774055"]],[9,196,306,493],9.5,24)
note("Encode A,T,C,G as 0,1,2,3. For digits a,b,c, read bit 16a + 4b + c of the hexadecimal integer, numbering from zero at the least significant bit. The last set is one of several optimizers.")
head("An exact enumeration using ranks")
p("Given any symmetric solution, its longest surviving walk ending at a state has length D between 0 and w − 1. As on page 3, set R(v) = D(v) − D(ρ(v)). The ranks are antisymmetric integers in the interval from 1 − w to w − 1. Every surviving edge increases by at least two.")
p("Conversely any antisymmetric ranks in this range define a solution by selecting all edges whose increase is less than two. No w surviving increases fit in the range. For ranks obtained from a solution this rule selects a subset of the original hits. Thus minimizing the number of these edges gives the true minimum.")
p("Four of the sixteen states are fixed and have rank zero. The remaining states form six pairs. Enumerate the four pairs of states whose letters come from distinct complementary pairs. With those choices fixed, the ranks at AA and TT are opposites, as are those at CC and GG. No edge connects these two groups. Therefore these last two free values can be minimized independently.")
p("The program width.py tests widths 1 through 9 with at most 15<super>4</super> outer assignments per width. It checks each resulting set by deleting its edges and propagating all possible endpoints for w steps. Theorem 2 proves the last row for arbitrarily large widths. This enumeration is finite and uses no optimization library.")
finish()

start("07     TWO FURTHER CONSEQUENCES","Longer words, with and without a window")
head("An extra term at an even window width")
p("Let w be even and n = tw + 1 with t ≥ 1. The usual rotation bound for a (w,n) hitting set charges each class of least period p at least ⌈p/w⌉ hits [3]. Symmetry requires at least the following many additional hits, summing over 1 ≤ d ≤ (n − 1)/2 with d congruent to 0 or 1 modulo w.")
eq("∑<sub>d</sub> q<super>(gcd(n,d)+1)/2</super>")
p("To see this, a surviving walk of w/2 steps starting or ending at a fixed state could be joined there with its reverse complement, giving w surviving steps. Thus on an arc of length L between fixed states, the first and last w/2 edges must each contain a hit when L ≥ w. Each full intervening block of w edges costs another. This gives at least 1 + ⌊L/w⌋ hits. When L &lt; w the same bound follows from page 2.")
p("For the two arcs d and n − d this gives t + 2 precisely at the stated residues, one more than the ordinary target. Now use the count on page 2. At prime n the allowed separations come from the t pairs of distances jw and n − jw, 1 ≤ j ≤ t, so there are t and the sum is qt. For DNA words of length 17, the extra count is at least eight at width 8 and at least four at width 16. This concerns symmetry of the hit set. It imposes no forward sampling requirement.")
head("Exact binary decycling at lengths five and seven")
p("At n = 5 the lower bound gives 12. At n = 7 it gives 26, and at least two further hits are necessary. For the latter, repeat the eight letters <b>10011100</b> indefinitely. Each length-seven edge belongs to a rotation class containing a fixed state, while neither end of the edge itself is fixed. The eight cases are checked directly in odd.py.")
p("If every arc between consecutive fixed states in those classes contained just one hit, the interior order on page 3 would increase strictly around the eight-step closed walk. Hence some arc has an extra hit. So does its distinct reverse-complement class. This proves the lower bound 28.")
p("The explicit binary sets in odd.py have sizes 12 and 28. Direct topological sorting verifies acyclicity after deletion. The longest remaining walks have lengths 6 and 24 respectively. These lengths certify the constructions and have not been minimized.")
note("The two kinds of lower bound have different baselines. The decycling result permits any finite wait. The window result limits the wait to a prescribed number of starts. Their extra terms cannot simply be added.")
finish()

start("08     SOURCES AND REPRODUCTION","What is established and how to check it")
head("Scope")
p("Marçais, Elder and Kingsford [1] discuss symmetric sketching and ask how small a symmetric decycling set can be. Babanskyy [2] proves that the ordinary rotation count is attainable for even word lengths, and gives an extra q at odd lengths by using paths between fixed states. We use that observation explicitly.")
p("Theorem 1 counts every two-fixed-state rotation class and adds separate obstructions involving two complementary pairs. Theorem 2 gives the exact answer at length three. We do not determine the general minimum at odd lengths or the general optimum with a prescribed window.")
head("Reproduction")
p("The "+link("https://github.com/bjquinn/left-to-solve-biology/tree/research/dna-forward-sampling/symmetric","public research folder")+" contains source, programs and recorded outputs. From that directory run the following commands with Python 3.12. Both checks use only the standard library and require assertions.")
p("python -I -B odd.py<br/>python -I -B width.py",10.2,15.5,"Sans-Bold",teal)
p("The first program independently groups fixed states by rotation, tests the chains and the filler separation on finite ranges, checks the triple construction and verifies the small binary certificates. The second computes the exact DNA triple table. Neither finite calculation substitutes for the general arguments.")
head("References")
p("[1] G. Marçais, C. S. Elder and C. Kingsford (2024). "+link("https://doi.org/10.1093/bioinformatics/btae629","k-nonical space: sketching with reverse complements")+". Bioinformatics 40(11), btae629. See Sections 5 and 6.",9.7,14.1)
p("[2] O. Babanskyy (2026). "+link("https://hexagonmath.org/2611.00240v1","A Parity Theorem for Reverse-Complement-Invariant Minimum Decycling Sets in q-ary de Bruijn Graphs")+". Hexagon 2611.00240v1, 10 November. Preprint. See Theorem 3.1 and the discussion of open questions.",9.7,14.1)
p("[3] B. Kille, R. Groot Koerkamp, D. McAdams, A. Liu and T. J. Treangen. "+link("https://doi.org/10.1093/bioinformatics/btae736","A near-tight lower bound on the density of forward sampling schemes")+". Bioinformatics 41(1), btae736. See the rotation bound and Section 5.1.",9.7,14.1)
note("OpenAI Codex was used extensively for the mathematical arguments, search, implementation, verification and writing. This version has been checked locally. It has had no external review or formal verification.")
finish()
c.save()
