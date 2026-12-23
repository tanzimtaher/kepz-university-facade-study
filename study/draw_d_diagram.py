import json,html
from pathlib import Path
f=json.load(open('faces.json')); out=Path('web/public/assets/compositions'); out.mkdir(exist_ok=True)
# Roof plan comparison of actual source outline and exact added cap rectangles.
wing_ids=[1356,2466,3050,2924,2984,3018]
caps=[
 ('J1',13.50,132.94,24.28,144.52),('J2',14.07,74.66,31.50,91.12),
 ('J3',101.0,132.94,106.13,140.87),('J4',144.48,101.85,149.72,109.17),
 ('J5',145.14,30.93,158.86,35.18),
 ('',105.88,121.36,110.85,132.94),('',105.88,101.85,128.71,111.31)]
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="930" viewBox="0 0 1400 930">','<rect width="1400" height="930" fill="#f5f1e8"/>','<defs><pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse"><path d="M0 7 L7 0" stroke="#823d27" stroke-width="1"/></pattern></defs>']
def txt(x,y,t,size=18,color='#24312c',weight='normal',anchor='start'):
 s.append(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{html.escape(t)}</text>')
txt(52,36,'KEPZ / COMPOSITION STUDY',14,'#975b43','bold');txt(52,80,'Complete the geometric envelope; keep the void inside.',33,weight='bold')
txt(52,109,'Actual extracted roof footprints, proposed roof plates and continuous perimeter frames. Model axes, not surveyed north.',15,'#59635a')
scale=3.14
for panel,ox,new in [('A',52,False),('B',745,True)]:
 oy=680
 def xy(x,y):return ox+x*scale,oy-y*scale
 def polygon(ps,fill,stroke='#454b42',width=1.4):
  s.append(f'<polygon points="{" ".join(f"{u:.2f},{v:.2f}" for u,v in [xy(x,y) for x,y in ps])}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>')
 txt(ox,154,'SOURCE ROOF OUTLINES' if not new else 'PROPOSED CONTINUOUS ROOF ENVELOPES',18,'#975b43','bold')
 # source roof fill low to high, shapes kept
 for i in [2924,3050,3018,2984,2466,1356]:
  loop=f[i]['loops'][0];polygon([(x,y) for x,y,z in loop], '#e4dfd2' if new else '#c6c2b5')
  for lo in f[i]['loops'][1:]:
   polygon([(x,y) for x,y,z in lo],'#f5f1e8')
 # maintain lower outline and cover exact missing joints; apply fill on new only
 for label,x1,y1,x2,y2 in caps:
  if new:polygon([(x1,y1),(x2,y1),(x2,y2),(x1,y2)],'#bb795a','#723f2c',1.3)
  else:polygon([(x1,y1),(x2,y1),(x2,y2),(x1,y2)],'url(#hatch)','#823d27',1.1)
 # new continuous perimeter lines derived from exact roof outlines incl original sloped edge
 if new:
  for ps in [[(13.5,132.94),(110.85,132.94),(110.85,154.89),(13.5,154.89)],[(0,82.73),(24.28,82.73),(24.28,144.56),(0,144.56)],[(14.07,59.42),(92.66,59.42),(92.66,91.12),(14.07,91.12)],[(105.88,101.85),(149.72,101.85),(149.72,121.36),(105.88,121.36)],[(145.14,30.93),(174.72,30.93),(169.87,109.17),(145.14,109.17)],[(91.74,35.18),(91.74,0),(158.86,6.57),(158.86,35.18)]]:
   polygon(ps,'none','#754934',2.8)
 # mark the five interface positions, not total redesign scope.
 for label,x1,y1,x2,y2 in caps:
  if not label:continue
  cx,cy=xy((x1+x2)/2,(y1+y2)/2)
  s.append(f'<circle cx="{cx}" cy="{cy}" r="14" fill="#8c4d33" stroke="#fff" stroke-width="1.5"/>')
  txt(cx,cy+5,label,13,'white','bold','middle')
 # separate court labels and points
 txt(*xy(56,112),'PUBLIC COURT',15,'#6c7767','bold','middle')
 txt(*xy(118,66),'SEMI-PUBLIC',15,'#6c7767','bold','middle')
 txt(*xy(118,61),'COURT',15,'#6c7767','bold','middle')
# footer
s.append('<path d="M700 141V706" stroke="#c5bdb0" stroke-width="1"/>')
txt(52,745,'FIVE MARKED INTERFACES',15,'#975b43','bold')
for j,line in enumerate(['J1  North–west tower corner: complete tall rectilinear outline','J2  West–commons: complete both stepped host rectangles','J3  North–connector: close upper-bar notch and shelter lower threshold','J4  Connector–east: complete elbow at both roof heights','J5  South–east: maintain uninterrupted meeting of the two wings']):
 txt(52,774+25*j,line,16)
s.append('<rect x="745" y="756" width="23" height="23" fill="#bb795a" stroke="#723f2c"/>');txt(780,774,'Proposed roof plates over spatial voids',17)
s.append('<rect x="745" y="794" width="23" height="23" fill="#e4dfd2" stroke="#454b42"/>');txt(780,812,'Retained roof footprint',17)
txt(745,851,'The caps are architectural envelope, not added floor area.',16,'#59635a')
txt(745,877,'Original slab profiles and courtyard voids retained.',16,'#59635a')
txt(52,910,'Concept plan only; support, circulation and fire safety require validation. The original north-bar roof skylight is retained.',14,'#59635a')
s.append('</svg>');(out/'roof-envelope.svg').write_text(''.join(s))
