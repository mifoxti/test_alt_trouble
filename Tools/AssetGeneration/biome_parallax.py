"""Original procedural pixel-layer studies, outside Content. Python 3 + Pillow."""
from pathlib import Path
import math
import random
from PIL import Image, ImageDraw, ImageOps
from acolyte_walk_v7 import pose, GROUND

OUT = Path(__file__).resolve().parents[2] / "Assets/Previews/Parallax"
W, H, VIEW, FLOOR = 512, 180, 352, 130
RATES = (0, .10, .24, .48, 1)
NAMES = ("Grove", "Garden", "Catacombs")


def clear():
    return Image.new("RGBA", (W, H))


def dot(d, x, y, radius, col):
    d.ellipse((x-radius, y-radius, x+radius, y+radius), fill=col)


def sky(top, horizon, rng):
    img = clear()
    d = ImageDraw.Draw(img)
    for y in range(H):
        f = min(1, (y//3)*3/115)
        rgb = tuple(round(a+(b-a)*f) for a,b in zip(bytes.fromhex(top),bytes.fromhex(horizon)))
        d.line((0,y,W-1,y),fill=rgb)
    return img


def ridge(d, rng, level, height, col, steps):
    values = [rng.randrange(-height, height+1) for _ in range(steps)]
    edge = []
    for x in range(W):
        k = x*steps/W
        a = int(k)
        f = (1-math.cos((k-a)*math.pi))/2
        n = round(level + (1-f)*values[a]+f*values[(a+1)%steps]+rng.uniform(-.58,.58))
        edge.append(n)
        d.line((x,n,x,H), col)
    return edge


def tuft(d,r,x,y,w,h,base,lit):
    for i in range(13):
        px = x+r.randint(-w,w)
        py = y+r.randint(-h,h)
        z = r.randint(2,5)
        d.ellipse((px-z,py-z//2,px+z,py+z//2),base)
        if i%2==0:
            d.line((px-1,py-z//2,px+2,py-z//2),lit)


def tree(d,r,x,y,h,c,light,leaf,top,garden=False):
    # Jagged trunks, branching above the canopy of the lower ridge.
    sig = r.choice((-1,1))
    u = x+sig*r.randint(1,5)
    v = x-sig*r.randint(0,5)
    d.polygon([(x-5,y),(x-2,y-6),(u-2,y-h//2),(v-1,y-h+5),(v+1,y-h+6),
               (u+2,y-h//2),(x+2,y-5),(x+4,y)], c)
    d.line([(x-2,y-6),(u-2,y-h//2),(v-1,y-h+6)],light)
    for sign in (-1,1):
        for i in range(3):
            base = y-h//2-i*h//7
            t = u+round((v-u)*i/3)
            a = t+sign*r.randint(4,8)
            b = a+sign*r.randint(5,10)
            by = base-r.randint(6,14)
            d.line([(t,base),(a,base-4),(b,by),(b+sign*3,by-5)],c)
            d.line([(t,base+1),(a,base-3),(a+sign*2,base-6)],c)
            d.line([(a,base-4),(a-sign,base-9),(a+sign*2,base-12)],c)
            if garden or r.random()<.54:
                tuft(d,r,b,by-4,6,3,leaf,top)
                if garden:
                    for m in range(6):
                        tx=b+r.randrange(-6,7)
                        length=r.randint(5,16)
                        d.line((tx,by-3,tx,by+length),leaf)
                        d.line((tx-1,by,tx-1,by+length-3),top)
                        d.point((tx,by+length+2),top)
    tuft(d,r,v,y-h,7,3,leaf,top)


def tower(d,x,y,col,skycol):
    d.rectangle((x-5,y-23,x+5,y+29),col)
    d.polygon([(x-7,y-23),(x-2,y-29),(x,y-38),(x+2,y-29),(x+7,y-23)],col)
    d.line((x,y-42,x,y-37),col)
    d.line((x-2,y-40,x+2,y-40),col)
    for i in (-3,1):
        d.rectangle((x+i,y-20,x+i+1,y-16),skycol)
    d.polygon([(x+3,y-17),(x+12,y-11),(x+20,y-10),(x+20,y+29),(x+3,y+29)],col)


def surface(garden,r):
    skyimg=sky(*(('79aac9','e5dfbf') if garden else ('494878','e9a198')),r)
    d=ImageDraw.Draw(skyimg)
    for i in range(22):
        x,y=r.randrange(W),r.randint(7,86)
        d.line((x,y,x+r.randint(4,36),y),'#c4d6d1' if garden else '#ba819b')
    if not garden:
        for i in range(58):
            d.point((r.randrange(W),r.randrange(40)),'#d7adbf')
        dot(d,78,40,9,'#fbd6ad')
        dot(d,82,37,8,'#856486')
    far,mid,near=clear(),clear(),clear()
    d=ImageDraw.Draw(far)
    c1,c2,c3 = ('#a5c1bb','#91b4b1','#80a6a4') if garden else ('#b48096','#a57490','#89678b')
    ridge(d,r,78,20,c1,10)
    ridge(d,r,88,14,c2,17)
    if not garden:
        tower(d,206,81,c3,c1)
        tower(d,439,86,c3,c1)
    else:
        for root in (35,185,350):
            for i in range(5):
                x=root+7*i
                y=r.randint(52,61)
                d.rectangle((x,y,x+2,104),c3)
                d.line((x-1,y,x+3,y),c3)
                if i%3: d.line((x-5,y-1,x+3,y-1),c3)
    ridge(d,r,98,9,c3,18)
    if not garden:
        for center in (206,439):
            d.polygon([(center-39,103),(center-17,86),(center+2,79),(center+24,80),
                       (center+36,90),(center+55,101),(center+47,109),(center-44,109)],c3)
    d=ImageDraw.Draw(mid)
    base,light = ('#699693','#79a49c') if garden else ('#6e5779','#805d7d')
    edge=ridge(d,r,111,12,base,13)
    for x in range(10,W-10,4):
        y=edge[x]-r.randrange(3,14)
        d.line((x,y,x,edge[x]),base)
        tuft(d,r,x,y,4,3,base,light)
    for x in (22,66,103,144,251,307,328,380,441,480):
        tree(d,r,x,edge[x],r.randrange(24,46),base,light,base,light,garden)
    d=ImageDraw.Draw(near)
    trunk,lit,leaf,tip = ('#456d70','#567f7a','#547d76','#6c9381') if garden else ('#453956','#594262','#613c5a','#774860')
    edge=ridge(d,r,128,9,trunk,14)
    for x in (31,88,151,248,281,370,454):
        tree(d,r,x,edge[x]+1,r.randint(37,69),trunk,lit,leaf,tip,garden)
    for x in range(9,W-9,6):
        tuft(d,r,x,edge[x],6,4,trunk,lit)
        if garden and r.random()<.35:
            d.line((x,edge[x]-6,x+2,edge[x]-7),'#bd9fa1')
            d.point((x+1,edge[x]-8),'#ecd3bf')
    if garden:
        for x,h in ((107,33),(123,29),(287,26),(306,49),(326,43)):
            y=edge[x]-h
            d.rectangle((x,y,x+5,edge[x]),'#7b9b93')
            d.line((x+1,y,x+1,edge[x]),'#99aea0')
            d.rectangle((x-1,y,x+6,y+2),'#9db39f')
            for q in range(y+5,edge[x],8):
                d.line((x,q,x+5,q),'#67877f')
            d.rectangle((x-2,edge[x]-3,x+7,edge[x]+1),trunk)
            d.line((x-1,edge[x]-4,x+6,edge[x]-4),lit)
    else:
        for x,y in ((30,109),(107,99),(285,94),(299,103)):
            dot(d,x,y,2,'#966073')
            d.line((x-1,y,x+1,y),'#e4a775')
            d.point((x,y+1),'#fada93')
    return skyimg,far,mid,near


def crypt(r):
    back=sky('11162a','222c44',r)
    far,mid,near=clear(),clear(),clear()
    for index,(layer,spacing,top,col,light) in enumerate((
        (far,32,55,'#252f47','#2a354e'),(mid,64,30,'#1c263c','#2b3950'),
        (near,128,7,'#151c2d','#283249'))):
        d=ImageDraw.Draw(layer)
        rad=spacing//2-(3+index*2)
        for x in range(0,W,spacing):
            m=x+spacing//2
            y=top+rad
            d.rectangle((x,0,x+spacing-1,H),col)
            d.ellipse((m-rad,top,m+rad,y+rad),fill=(0,0,0,0))
            d.rectangle((m-rad,y,m+rad,H),fill=(0,0,0,0))
            d.arc((m-rad-2,top-2,m+rad+2,y+rad+2),180,360,light,2)
            for s in (-1,1):
                u=m+s*(rad+1)
                d.line((u,y,u,H),light,2)
                for j in range(y,H,7+index*3):
                    d.line((u,j,u+s*(2+index),j),light)
                d.rectangle((u-3,y-1,u+3,y+1),light)
            for j in range(4,top-4,6):
                d.line((x+2,j,x+spacing-3,j),light)
            if index==0:
                for j in (92,110,128):
                    d.rectangle((x,j,x+spacing-1,j+2),light)
                    for k in range(3):
                        dot(d,x+7+7*k,j-2,2,col)
            if index==1 and x%128==0:
                dot(d,x+6,76,5,'#28415a')
                dot(d,x+6,76,2,'#38607a')
                d.line((x+6,74,x+6,77),'#77bccb')
    d=ImageDraw.Draw(near)
    for x in range(0,W,128):
        for j in range(0,128,10):
            d.line((x,j,x+6,j),'#242c42')
        d.rectangle((x,95,x+10,100),'#192338')
        d.line((x,95,x+10,95),'#344059')
        dot(d,x+6,91,5,'#233c55')
        dot(d,x+6,91,3,'#2c5974')
        d.polygon([(x+5,93),(x+6,87),(x+7,92)],'#64b9d1')
        d.point((x+6,92),'#c4f4e3')
        for q in (14,21,32,93,105,109):
            d.line((x+q,8,x+q,8+r.randint(4,17)),'#182134')
    return back,far,mid,near


def ground(which,r):
    layer=clear()
    d=ImageDraw.Draw(layer)
    dark,base,stone,trim,glint=[
        ('#1c1824','#372534','#5f3d44','#723447','#b75d5a'),
        ('#231f29','#483338','#906353','#486847','#9fbb64'),
        ('#0b0c14','#181626','#342e42','#4d4961','#706785')][which]
    d.rectangle((0,FLOOR,W,H),dark)
    for y in range(FLOOR,H,8):
        for x in range(-8 if y%16==2 else 0,W,16):
            if which==2:
                d.rectangle((x,y,x+14,y+6),base)
                d.line((x,y,x+14,y),stone)
                d.line((x,y+1,x,y+5),stone)
            else:
                for i in range(8):
                    px,py=x+r.randrange(15),y+r.randrange(7)
                    dot(d,px,py,r.randrange(2,5),base)
                    d.line((px-1,py-2,px+1,py-2),stone)
    for x in range(W):
        d.line((x,FLOOR,x,FLOOR+r.randrange(2,6)),trim)
        d.point((x,FLOOR),glint)
        if which!=2 and r.random()<.3:
            d.line((x,FLOOR-1,x+r.randrange(-2,3),FLOOR-r.randint(2,5)),trim)
    return layer


def render(index):
    r=random.Random(437+index)
    layers=list(crypt(r) if index==2 else surface(index==1,r))+[ground(index,r)]
    name=NAMES[index]
    for j,layer in enumerate(layers):
        layer.resize((2*W,2*H),0).save(OUT/f'{name}_{j}.png')
    # Pixel-accurate walk speed including the contact frame at the turnaround.
    steps=144
    scaled=[img.resize((2*W,2*H),0) for img in layers]
    def compose(distance):
        scene=Image.new("RGBA",(2*VIEW,2*H))
        for layer,rate in zip(scaled,RATES):
            offset=round(distance*rate)
            scene.alpha_composite(layer.crop((offset,0,offset+2*VIEW,2*H)))
        return scene

    palette=compose(0).convert("RGB")
    atlas=Image.new("RGB",(2*VIEW,4*H))
    atlas.paste(palette)
    atlas.paste(compose(steps),(0,2*H))
    for j in range(12):
        sprite=pose(2*j)
        atlas.paste(sprite,(j*58,2*H),sprite)
    colors=atlas.quantize(colors=256)
    frames=[]
    for direction in (1,-1):
        for t in range(steps):
            distance=t if direction==1 else steps-t
            scene=compose(distance)
            actor=pose(t%24)
            if direction<0:
                actor=ImageOps.mirror(actor)
            scene.alpha_composite(actor,(VIEW-32,2*FLOOR-GROUND-1))
            if t==0 and direction==1:
                scene.convert("RGB").save(OUT/f'{name}.png')
            frames.append(scene.convert('RGB').quantize(palette=colors,dither=Image.Dither.NONE))
    times=[60]*len(frames)
    times[0]=times[steps]=420
    frames[0].save(OUT/f'{name}.gif',save_all=True,append_images=frames[1:],
                   duration=times,disposal=1,loop=0,optimize=False)


if __name__=="__main__":
    OUT.mkdir(exist_ok=True,parents=True)
    for index in range(3):
        render(index)
