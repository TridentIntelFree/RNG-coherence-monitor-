import sys
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch

scan = open(sys.argv[1]).read().strip()
ss = getSampleStyleSheet()
body = ParagraphStyle('b', parent=ss['Normal'], fontSize=10.5, leading=14.5, spaceAfter=6)
h = ParagraphStyle('h', parent=ss['Heading2'], fontSize=12.5, spaceBefore=9, spaceAfter=4)
P = lambda t: Paragraph(t, body)
def table(rows, widths):
    t = Table(rows, colWidths=widths)
    t.setStyle(TableStyle([('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 9), ('FONT', (0, 1), (-1, -1), 'Helvetica', 9),
                           ('GRID', (0, 0), (-1, -1), 0.4, colors.grey), ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#eeeeee')),
                           ('ALIGN', (1, 1), (-1, -1), 'RIGHT')]))
    return t
s = []
s.append(Paragraph('Twisted cubic blocks and new lower bounds for W(3,10), W(3,17), W(3,26) and W(3,27)', ss['Title']))
s.append(P('<b>John Bowen Horton</b> (independent researcher, southwest Virginia)<br/>'
           'with <b>Claude</b> (Anthropic), deep research assistant: search code, computation and verification<br/>5 December 2026'))
s.append(Paragraph('Abstract', h))
s.append(P('Kim (arXiv:2610.32000) obtained the best known three-colour van der Waerden bounds W(3,k) for 9 &lt;= k &lt;= 28 by '
           'multiplying a k-polychromatic power-residue block of prime size q by a two-colour Legendre base (for k &gt;= 13 the base primes are from Monroe and Pouly). We give a new family of '
           'blocks of composite size q = 3p: a cubic-residue colouring mod p twisted by u mod 3. It beats Kim at four lengths: '
           'W(3,10) &gt; 11,485,614, W(3,17) &gt; 773,497,340,367 (2.4 times Kim\'s bound), W(3,26) &gt; 31,598,500,452,164,952 and '
           'W(3,27) &gt; 129,115,808,571,510,693. The family was found by drawing a block returned by a symmetric SAT search '
           'and reading its formula off the picture. All blocks and bases were re-verified by us with separately written code; the work has not yet been externally reviewed.'))
s.append(table([['', 'New bound', 'Kim (2026)', 'Gain'],
                ['W(3,10)', '11,485,614', '10,036,978', '1.14x'],
                ['W(3,17)', '773,497,340,367', '322,418,152,373', '2.40x'],
                ['W(3,26)', '31,598,500,452,164,952', '30,639,564,694,458,152', '1.03x'],
                ['W(3,27)', '129,115,808,571,510,693', '125,953,055,019,377,007', '1.03x']],
               [0.9 * inch, 2.0 * inch, 2.0 * inch, 0.7 * inch]))
s.append(Paragraph('1. The product theorem (Kim, Theorem 2.1)', h))
s.append(P('A 3-colouring m of Z<sub>q</sub> is <i>k-polychromatic</i> if every k-term progression mod q with nonzero difference '
           'meets all three colours. If beta is a 2-colouring of {0, ..., n-1} with no monochromatic k-AP, then '
           'chi(qt + u) = S(u)[beta(t)], with S(u) = {0,1,2} minus m(u), has no monochromatic k-AP on {0, ..., qn-1}: '
           'a progression whose difference q does not divide would give a k-AP mod q avoiding one colour of m, and one whose '
           'difference is a multiple of q stays in one residue class, where the colour determines beta. Hence W(3,k) &gt; qn. '
           'The theorem places no condition on q; Kim\'s power-residue blocks all have prime q.'))
s.append(Paragraph('2. Twisted cubic blocks', h))
s.append(P('Let p be prime with p = 1 (mod 3), and let I(y) be the discrete logarithm of y mod p, reduced mod 3. For u in Z<sub>3p</sub> set '
           '<b>m(u) = (I(u mod p) + (u mod 3)) mod 3</b> if p does not divide u, and m(u) = u mod 3 otherwise. '
           'Kim\'s paper does not combine a residue character mod p with u mod 3; its only composite modulus is 2p, for two colours. '
           'By the Chinese remainder theorem, a progression in Z<sub>3p</sub> is a pair of progressions mod 3 and mod p, and scaling '
           'the mod-p part shifts I by a constant. So m is k-polychromatic exactly when, for every b in Z<sub>p</sub> and all '
           'S, r<sub>0</sub>, rho in Z<sub>3</sub>, the values I(b+j) + S + r<sub>0</sub> + j rho (j &lt; k, with the rule for the term '
           'divisible by p) take all three values. The checker fam3p.c tests this in time about 27pk.'))
s.append(table([['k', 'p', 'block q = 3p', 'base prime P (source)', 'base length n'],
                ['10', '37', '111', '11,497 (Kim)', '103,474'], ['17', '5,557', '16,671', '2,899,861 (Monroe/Pouly)', '46,397,777'],
                ['26', '198,259', '594,777', '2,125,065,391 (Monroe/Pouly)', '53,126,634,776'], ['27', '394,549', '1,183,647', '4,195,501,393 (Monroe/Pouly)', '109,083,036,219']],
               [0.4 * inch, 0.8 * inch, 1.0 * inch, 2.1 * inch, 1.3 * inch]))
s.append(Spacer(1, 5))
s.append(P('At all other lengths from 9 to 28 the family\'s best block is smaller than Kim\'s. Three of the four wins are at lengths '
           'where Kim reused the previous length\'s block (10, 17, 26).'))
s.append(Paragraph('3. How it was found', h))
s.append(P('We searched for k-polychromatic blocks with an exact SAT encoding (CaDiCaL via PySAT), forcing invariance under a '
           'subgroup of order t of the unit group, which shrinks the problem by about t. Kim\'s q = 97 block (k = 9) comes back in '
           'under a second this way; without the symmetry the same solver gave no answer in 4 minutes. At k = 10 the search first found '
           'a prime block of size 109 (twelve cubic-type classes grouped into three colours, W(3,10) &gt; 11,278,666), and then, '
           'searching composite sizes, a block of size 111 = 3 x 37. Drawn as a 3 x 37 grid, every column of that block holds all three '
           'colours, shifting by one with each cubic class (figure, top right). That picture is the formula above.'))
s.append(Image('/home/claude/vdw/blocks_viz.png', width=6.6 * inch, height=4.62 * inch))
s.append(P('<font size="8.5">Top: colour patterns of Kim\'s q = 97 block, our q = 109 block, and our q = 111 block (3 x 37 layout). '
           'Middle: number of terms each progression needs to see all three colours. Bottom: histogram of that slack.</font>'))
s.append(Paragraph('4. Verification', h))
s.append(P('All checks here were written and run by us with separately written programs; none is an external review. <b>Blocks.</b> orbcheck.c first checks directly that m(hx) = m(x) for every x, for a multiplier h with h = 1 mod 3 and '
           'h = g<super>3</super> mod p. Progressions with differences d and hd then have the same colours, so it checks every start for one '
           'difference in each explicitly built orbit. All four blocks pass, and each fails at length k-1 (control). For q = 111 and '
           'q = 16,671 a plain brute force over all progressions agrees (277,905,570 progressions for q = 16,671).'))
s.append(P('<b>Bases.</b> We re-verified the Legendre bases ourselves (those of Kim\'s Table 1; for k = 17, 26, 27 the primes are from Monroe and Pouly, as Kim acknowledges). A k-AP in {0, ..., (k-1)P} either has difference P (the '
           'single progression 0, P, ..., (k-1)P, which alternates colours) or reduces mod P to a scaled window of k consecutive residues, '
           'so the base is valid exactly when no such window has constant quadratic character on its nonzero elements. All four pass '
           '(P up to 4.2 x 10<super>9</super>, primality by deterministic Miller-Rabin). The test agrees with a full brute force at k = 10 '
           'and rejects a bad prime.'))
s.append(P('<b>Full colourings.</b> The W(3,10) certificate (11,485,614 digits) passes a verifier that reads only the certificate. '
           'Direct scan: ' + scan + ' For W(3,17), 300 million sampled progressions on the 773-billion-long colouring, computed on the fly, '
           'were all non-monochromatic.'))
s.append(Paragraph('5. Negative results and correction', h))
s.append(P('Grouped-class prime blocks (colour a function of dlog mod e, e &lt;= 24) found nothing beyond Kim at k = 10 (q &lt;= 6000), '
           '11, 12, 13 and 17 (several thousand each). The k = 27 and k = 28 family sweeps stopped at a 400 s limit. '
           '<b>Correction:</b> our earlier W(3,10) note said Kim used only one residue class per colour; his Section 3 also tried '
           'grouping six classes into three colours.'))
s.append(Paragraph('6. Data, code and references', h))
s.append(P('github.com/TridentIntelFree/RNG-coherence-monitor-, folders research/van-der-waerden/three-colour-3p-family and three-colour-W3-10. '
           'Earlier three-term records: doi:10.5281/zenodo.24853406. '
           'S. Kim, Polychromatic blocks and explicit lower bounds for multicolour van der Waerden numbers, arXiv:2610.32000 (2026). D. Monroe, New lower bounds for van der Waerden numbers using distributed computing, arXiv:1603.03301. '
           'B. Pouly, Succinct Rabung certificates and recurrence-closed lower bounds for van der Waerden numbers, Zenodo, doi:10.5281/zenodo.23337824 (2026).'))
SimpleDocTemplate('/home/claude/vdw/W3k_twisted_cubic_blocks_2026-12-05.pdf', pagesize=letter, leftMargin=0.85 * inch, rightMargin=0.85 * inch,
                  topMargin=0.75 * inch, bottomMargin=0.75 * inch).build(s)
print('ok')
