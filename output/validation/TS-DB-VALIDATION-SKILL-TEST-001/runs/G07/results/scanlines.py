import json
from pathlib import Path
from PIL import Image
p=Path('cases/K1/original.png'); im=Image.open(p).convert('RGB')
for y,x1,x2 in [(600,200,800),(700,400,700),(145,550,650),(1248,300,500),(1249,300,500),(1250,300,500),(1251,300,500),(1252,300,500),(1253,300,500)]:
 spans=[];start=None
 for x in range(x1,x2+1):
  r,g,b=im.getpixel((x,y)); ink=r>150 and g<200 and b>150
  if ink and start is None:start=x
  if start is not None and (not ink or x==x2):
   end=x if ink else x-1; spans.append([start,end,end-start+1]);start=None
 print(y,spans)
