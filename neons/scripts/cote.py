# N10 contre les neuf autres, en gris, enseignes et entourage comme sur les planches
from PIL import Image
o=['N10','N3','N2','N4','N5','N6','N7','N8','N9','N11']; P=Image.new('RGB',(2200,1000),'white')
for i,n in enumerate(o): P.paste(Image.open(f'face/{n}.png').convert('L').convert('RGB').crop((450,60,750,1440)).resize((215,990)),(i*220,0))
P.save('cote_n10.png')
