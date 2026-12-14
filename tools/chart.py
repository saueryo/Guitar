import sys, json
from PIL import Image, ImageDraw, ImageFont
F="/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"
def f(s): return ImageFont.truetype(F,s)
SHAPES={  # frets 6->1 (None mute, 0 open), fingers
 "Am":([None,0,2,2,1,0],[0,0,2,3,1,0]),
 "C": ([None,3,2,0,1,0],[0,3,2,0,1,0]),
 "G": ([3,2,0,0,0,3],[2,1,0,0,0,3]),
 "A": ([None,0,2,2,2,0],[0,0,1,2,3,0]),
 "E": ([0,2,2,1,0,0],[0,2,3,1,0,0]),
 "D": ([None,None,0,2,3,2],[0,0,0,1,3,2]),
 "F": ([None,None,3,2,1,0],[0,0,3,2,1,0]),
 "A#":([None,1,3,3,None,None],[0,1,3,4,0,0]),
}
COL={"Am":(0,150,170),"C":(220,60,60),"G":(40,140,60),"A":(140,60,170),"E":(40,90,200),
     "D":(200,130,0),"F":(40,90,200),"A#":(140,60,170)}
def mini(d,x,y,name,gap,fh,faded=False):
    fr,fi=SHAPES[name]; c=COL[name]
    if faded: c=tuple(int(v+(255-v)*0.55) for v in c)
    ln=(60,60,60) if not faded else (170,170,170)
    W=5*gap
    d.rectangle([x,y-5,x+W,y],fill=ln)
    for i in range(6): d.line([x+i*gap,y,x+i*gap,y+4*fh],fill=ln,width=2)
    for j in range(5): d.line([x,y+j*fh,x+W,y+j*fh],fill=ln,width=2)
    r=int(gap*0.42)
    for i in range(6):
        sx=x+i*gap; v=fr[i]
        if v is None: d.text((sx-r,y-2.4*r-6),"×",font=f(int(2*r+4)),fill=(150,150,150))
        elif v==0: d.ellipse([sx-r*0.7,y-2*r-4,sx+r*0.7,y-0.6*r-4],outline=ln,width=2)
        else:
            cy=y+(v-0.5)*fh
            d.ellipse([sx-r,cy-r,sx+r,cy+r],fill=c)
            if r>=10: d.text((sx-r*0.4,cy-r*0.75),str(fi[i]),font=f(int(r*1.5)),fill="white")
def render(title,sub,bars,out):
    W=1080; per=3; bw=W//per; bh=330
    rows=(len(bars)+per-1)//per
    top=230
    im=Image.new("RGB",(W,top+rows*bh+40),"white"); d=ImageDraw.Draw(im)
    d.text((30,25),title,font=f(46),fill="black")
    y=95
    for line in sub:
        d.text((30,y),line,font=f(28),fill=(80,80,80)); y+=40
    cur=None
    for i,bar in enumerate(bars):
        x=(i%per)*bw; y=top+(i//per)*bh
        d.rounded_rectangle([x+8,y+6,x+bw-8,y+bh-8],radius=14,outline=(190,190,190),width=2)
        d.text((x+20,y+14),f"{i+1}小節",font=f(26),fill=(110,110,110))
        ev=[(b,c) for b,c in enumerate(bar) if c]
        if ev==[(0,"休")]:
            d.text((x+bw/2-60,y+130),"休み",font=f(60),fill=(150,150,150)); cur="休"; continue
        if not ev:
            if cur in (None,"休"):
                d.text((x+bw/2-60,y+130),"休み",font=f(60),fill=(150,150,150)); continue
            d.text((x+bw-130,y+14),"つづき",font=f(26),fill=(150,150,150))
            d.text((x+30,y+60),cur,font=f(54),fill=tuple(int(v+(255-v)*0.55) for v in COL[cur]))
            mini(d,x+150,y+110,cur,30,40,faded=True); continue
        if ev[0][0]!=0 and cur:
            ev=[(0,cur+"*")]+ev
        n=len(ev)
        for k,(b,c) in enumerate(ev):
            faded=c.endswith("*"); c=c.rstrip("*")
            if c=="休":
                cx=x+20+k*(bw-30)//n
                d.text((cx+10,y+160),"休",font=f(50),fill=(150,150,150))
                cur="休"; continue
            col=COL[c] if not faded else tuple(int(v+(255-v)*0.55) for v in COL[c])
            if n==1:
                d.text((x+30,y+60),c,font=f(54),fill=col)
                mini(d,x+150,y+110,c,30,40)
            else:
                slot=(bw-30)//n; cx=x+18+k*slot
                gap=min(26,(slot-28)//5); fh=int(gap*1.35)
                d.text((cx+4,y+52),c,font=f(40 if n<3 else 32),fill=col)
                mini(d,cx+12,y+160,c,gap,fh,faded=faded)
                lab="前のつづき" if faded else (f"{b+1}拍目〜" if b else "1拍目〜")
                d.text((cx+4,y+100),lab,font=f(20 if n<3 else 17),fill=(110,110,110))
            if not faded: cur=c
    im.save(out); print(out,im.size)
if __name__=="__main__":
    spec=json.load(open(sys.argv[1])); render(spec["title"],spec["sub"],spec["bars"],spec["out"])
