import render_notation as rn
import notes
from glyphs import *
doc=rn.SvgDoc(); doc.height=1550
doc.rect(0,0,1700,1550,rn.PAPER)
top=40
for i,bs in enumerate([notes.BARS[:4], notes.BARS[4:8], notes.BARS[8:12]]):
    rn.draw_system(doc, bs, top+i*370, first=(i==0))
rn.draw_coda(doc, notes.BARS[12], top+3*370)
open('../output/test-score.svg','w').write(doc.render())
