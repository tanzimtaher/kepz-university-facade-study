"""Manual semantic vector trace of Raffia Afroz's annotated photograph.
Coordinates intentionally remain image-space; no scale or north certification."""
from pathlib import Path
import json, math
from xml.sax.saxutils import escape
out=Path('web/public/assets')
# Full source photo positions, selected site perimeter and major room/block boundaries.
site=[(182,294),(578,184),(758,133),(756,437),(1057,445),(1053,642),(1046,1450),(453,1454),(457,1000),(109,1000),(109,800),(91,768),(79,748),(80,706),(105,699),(111,314),(127,293)]
# Traces are deliberately semantic, not CAD dimensional reconstruction.
blocks=[
('Upper academic wing',[(274,281),(578,264),(577,412),(329,414),(327,376),(275,378)],8),
('West wing',[(194,374),(327,375),(329,711),(196,735)],8),
('Courtyard edge',[(197,710),(329,710),(502,709),(500,797),(296,794),(297,763),(198,767)],4),
('Upper open volume',[(579,269),(757,259),(754,526),(566,522),(570,415)],4),
('Central link',[(567,527),(754,531),(752,670),(559,669)],4),
('East wing',[(754,529),(926,531),(949,567),(946,607),(986,609),(985,646),(928,648),(927,733),(979,737),(986,908),(895,912),(877,854),(852,848),(854,678),(750,674)],6),
('South courtyard edge',[(499,852),(552,847),(855,854),(923,911),(922,955),(486,954),(484,910)],5),
]
courts=[
('Courtyard 1',[(338,420),(563,421),(553,714),(330,705)],(447,564)),
('Courtyard 2',[(520,684),(861,682),(861,851),(506,845)],(685,755)),
('Open arrival lawn',[(115,799),(293,790),(450,811),(469,994),(114,994)],(276,917)),
('Garden 1',[(484,1003),(682,1005),(676,1103),(479,1100)],(574,1055)),
('Garden 2',[(473,1120),(544,1120),(543,1170),(475,1172)],None),
('Garden 3',[(566,1120),(670,1120),(670,1176),(557,1173)],None),
('Garden 4',[(474,1191),(544,1191),(543,1267),(471,1267)],None),
('Garden 5',[(558,1191),(670,1191),(670,1265),(558,1264)],None),
('Garden 6',[(556,1284),(675,1283),(672,1438),(550,1438)],None),
]
paths=[
[(459,974),(958,978),(956,1010),(456,1009)],
[(678,1024),(705,1025),(702,1426),(673,1428)],
[(927,1022),(958,1022),(957,1438),(931,1437)],
[(475,1097),(685,1096),(685,1118),(475,1119)],
[(469,1173),(687,1174),(687,1193),(469,1192)],
[(463,1267),(683,1267),(683,1286),(463,1285)],
[(468,1435),(965,1432),(965,1450),(463,1450)],
[(110,765),(479,766),(479,787),(110,785)],
[(483,799),(514,799),(508,850),(480,849)]
]
# Major internal divisions visible in the drawing, not a room-by-room transcription.
walls=[
[(275,281),(274,381)],[(310,282),(309,377)],[(430,279),(432,380)],[(486,274),(485,412)],
[(329,377),(577,375)],[(430,375),(430,412)],[(491,375),(491,411)],[(530,375),(530,412)],
[(197,510),(327,515)],[(197,556),(327,559)],[(236,512),(236,556)],[(196,706),(327,706)],
[(222,709),(223,737)],[(255,710),(255,738)],[(290,710),(290,740)],[(298,762),(298,792)],[(356,711),(354,759)],
[(399,713),(399,794)],[(443,712),(443,795)],[(466,713),(467,794)],
[(566,526),(755,669)],[(755,529),(563,668)],[(754,560),(875,561)],[(754,624),(851,625)],
[(843,568),(843,668)],[(874,533),(874,561)],[(899,533),(899,565)],[(928,570),(928,638)],[(918,736),(977,739)],
[(897,790),(982,793)],[(892,850),(982,852)],[(499,885),(861,887)],[(555,852),(554,954)],[(699,852),(698,953)],
[(782,852),(782,953)],[(857,890),(858,954)],[(484,916),(552,916)],[(518,911),(518,953)]
]
field=[(690,1026),(943,1032),(939,1399),(687,1399)]
basket=[(473,1280),(546,1283),(546,1440),(465,1442)]
trees=[(515,490,35),(718,749,32),(208,883,34),(209,922,28),(249,917,14),(405,934,17),(782,449,22),(815,451,20),(919,451,24),(977,470,30),(988,509,20),(979,584,24),(496,1021,28),(500,1058,25),(1022,1032,24),(1011,1090,28),(1007,1167,25),(1005,1258,24),(991,1395,22)]
def pts(p):return ' '.join(f'{x},{y}' for x,y in p)
parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="60 100 1030 1380" role="img" aria-labelledby="title desc">','<title id="title">KEPZ campus plan — semantic vector trace</title><desc id="desc">Drawing traced from the photographed annotated plan. Not measured or georeferenced.</desc>','<rect x="60" y="100" width="1030" height="1380" fill="#f9f8f1"/>','<g id="site-boundary">',f'<polygon points="{pts(site)}" fill="#eeeee6" stroke="#7f9290" stroke-width="2.5" stroke-dasharray="9 5"/>','</g>','<g id="landscape" stroke="#8b9f83" stroke-width="1.4">']
for name,p,c in courts:parts.append(f'<polygon points="{pts(p)}" fill="#d8e1c9"><title>{escape(name)}</title></polygon>')
parts.append('</g><g id="circulation" fill="#cecac0" stroke="#a19e90" stroke-width="1">')
for p in paths:parts.append(f'<polygon points="{pts(p)}"/>')
parts.append('</g><g id="building-footprints" fill="#fdfcf9" stroke="#383f3c" stroke-width="3" stroke-linejoin="round">')
for name,p,h in blocks:parts.append(f'<polygon points="{pts(p)}"><title>{escape(name)}</title></polygon>')
parts.append('</g><g id="major-partitions" fill="none" stroke="#6a7774" stroke-width="2">')
for p in walls:parts.append(f'<polyline points="{pts(p)}"/>')
parts.append('</g><g id="courtyard-paths" fill="none" stroke="#849876" stroke-width="4" stroke-linecap="round">')
parts.append('<path d="M 329 579 C 399 593 431 539 471 532 S 520 533 568 513"/><path d="M 748 678 C 750 722 703 721 701 761 S 694 810 695 848"/>')
parts.append('</g><g id="sports" stroke="#f9f9f0" stroke-width="2.7" fill="#92a57f">')
parts.append(f'<polygon points="{pts(field)}"/><polygon points="{pts(basket)}"/>')
parts.append('<rect x="705" y="1058" width="220" height="320" rx="4" fill="none"/><path d="M705 1218 H925" fill="none"/><circle cx="815" cy="1218" r="28" fill="none"/><rect x="767" y="1058" width="96" height="60" fill="none"/><rect x="767" y="1318" width="96" height="60" fill="none"/><rect x="791" y="1058" width="48" height="22" fill="none"/><rect x="791" y="1356" width="48" height="22" fill="none"/><rect x="482" y="1293" width="48" height="135" rx="2" fill="none"/><path d="M482 1360 H530" fill="none"/><circle cx="506" cy="1360" r="11" fill="none"/><path d="M482 1310 Q506 1341 530 1310 M482 1411 Q506 1380 530 1411" fill="none"/>')
parts.append('</g><g id="trees" fill="#b5c69a" fill-opacity=".8" stroke="#739260" stroke-width="1.8">')
for x,y,r in trees:parts.append(f'<circle cx="{x}" cy="{y}" r="{r}"/><circle cx="{x}" cy="{y}" r="3.5" fill="#58784d"/>')
parts.append('</g><g id="labels" fill="#344038" text-anchor="middle" font-family="Arial,sans-serif" font-size="18">')
for name,p,c in courts:
 if c and name.startswith('Courtyard'):parts.append(f'<text x="{c[0]}" y="{c[1]}" paint-order="stroke" stroke="#d8e1c9" stroke-width="5">{escape(name.upper())}</text>')
parts.append('<text x="815" y="1234" fill="#f9f9f0" font-size="16" paint-order="stroke" stroke="#92a57f" stroke-width="4">SPORTS FIELD</text><text x="283" y="958" font-size="15">OPEN LANDSCAPE</text></g></svg>')
(out/'site-plan.svg').write_text(''.join(parts))
json.dump(dict(site=site,blocks=blocks,courts=courts,paths=paths,field=field,basket=basket,trees=trees,walls=walls),open('plan_geometry.json','w'))
