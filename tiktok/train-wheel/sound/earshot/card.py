from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1080,1920
F="/usr/share/fonts/opentype/inter/Inter-Black.otf"
img=Image.new("RGBA",(W,H),(0,0,0,0))
lines=[("NO STEERING",(255,255,255)),("WHEEL?",(255,206,61))]
fs=150
font=ImageFont.truetype(F,fs)
d=ImageDraw.Draw(img)
ws=[d.textbbox((0,0),t,font=font) for t,_ in lines]
maxw=max(b[2]-b[0] for b in ws)
while maxw>900:
    fs-=4; font=ImageFont.truetype(F,fs); ws=[d.textbbox((0,0),t,font=font) for t,_ in lines]; maxw=max(b[2]-b[0] for b in ws)
lh=int(fs*1.02); top=250; padx=50; pady=40
th=lh*len(lines)
x0=(W-maxw)//2-padx; x1=(W+maxw)//2+padx; y0=top; y1=top+th+2*pady-int(fs*0.12)
# soft shadow + panel
sh=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((x0,y0+12,x1,y1+12),36,fill=(0,0,0,150))
img=Image.alpha_composite(img,sh.filter(ImageFilter.GaussianBlur(18)))
d=ImageDraw.Draw(img)
d.rounded_rectangle((x0,y0,x1,y1),36,fill=(14,17,26,235),outline=(255,255,255,40),width=3)
y=y0+pady-ws[0][1]
for (t,c),b in zip(lines,ws):
    w=b[2]-b[0]; d.text(((W-w)//2-b[0],y),t,font=font,fill=c); y+=lh
img.save("card.png"); print(fs,x0,y0,x1,y1)
