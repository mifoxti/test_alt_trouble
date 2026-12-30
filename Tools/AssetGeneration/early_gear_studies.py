"""Hand-pixelled early-game design studies. Run with Python 3 and Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[2] / "Assets/Previews/Relics/Early"
# Outline, shadow, local colour, edge, glint. All coordinates are logical pixels.
WOOD = ['301d24','593429','965635','cc8550','f6b978']
ROCK = ['231c2b','423848','655866','94818b','d2bca9']
IRON = ['28202a','534351','857583','bcadb1','f2dfce']
RED = ['341525','6b243c','aa3548','e04d51','ff9980']
BONE = ['38262b','805447','b8835a','e1b983','fff0bd']
TEAL = ['192732','25494b','386e69','5cb0a0','b3efcc']
PINK = ['321e37','63365b','9e5683','d58daf','ffcfcb']
BRASS = ['34202a','724238','ae6943','d39354','ffdc8d']


class Icon:
    def __init__(self, size=20):
        self.im = Image.new("RGBA", (size, size))
        self.d = ImageDraw.Draw(self.im)

    def L(self, ramp, n, *xy):
        self.d.line(xy, '#' + ramp[n])

    def P(self, ramp, n, *xy):
        self.d.polygon(xy, '#' + ramp[n])

    def mark(self, x, y, ramp, rows):
        for j, row in enumerate(rows):
            for i, char in enumerate(row):
                if char != '.':
                    self.im.putpixel((x+i, y+j), bytes_to_color(ramp[int(char)]))

    def grip(self, end, start=1):
        for i in range(start, end+1):
            y = self.im.height-1-i
            self.L(WOOD, 2, i, y, i, y)
            if i % 4 != 0:
                self.L(WOOD, 3 if i % 3 else 2, i, y-1, i, y-1)
            else:
                self.L(WOOD, 1, i, y-1, i, y-1)

    def export(self, outline):
        a = self.im.getchannel('A')
        # One-pixel outline on the four sides, leaving diagonal corners chamfered.
        bg = Image.new('RGBA', a.size)
        m = Image.new('L',a.size)
        for x,y in [(0,1),(0,-1),(-1,0),(1,0)]:
            m.paste(255,(x,y,x+a.width,y+a.height),a)
        bg.paste('#'+outline,mask=m)
        bg.alpha_composite(self.im)
        bg=bg.crop(bg.getbbox())
        return bg.resize((bg.width*2,bg.height*2),Image.Resampling.NEAREST)


def bytes_to_color(value):
    return (*bytes.fromhex(value),255)


def mineral(row, alt):
    c=Icon(10)
    c.mark(1,1, ROCK, [
        '...33...', '..4322..', '.333221.', '32221111',
        '23211221','1212321.', '.11211..','...1....'])
    maps = [
        [['.....3..','....32..','..343...','.22.1...','....3...','..23....','..1.....'],
         ['..3.....','.42..3..','.21.32..','...41...','..32....','..1..3..','.....1..']],
        [['..43....','.43243..','..2.32..','...432..','..432...','.431....','..2.....'],
         ['...43...', '..4323..','.43.32..','.3.32...','..32..3.','.32..32.','....21..']],
        [['....4...','...32...','.4.32...','.323...4','.133..32','..23221.','....1...'],
         ['.....4..','...432..','..432...','..21.43.','.43.32..','.2..1...','...3....']]
    ]
    c.mark(1,1,[RED,BONE,PINK][row],maps[row][alt])
    if not alt:
        c=Icon(8)
        c.mark(1,1,ROCK,[
            ['..33..','.3221.','322211','231121','11211.','..11..'],
            ['..33..','.32211','322211','23112.','.1211.','.11...'],
            ['..3.3.','.3221.','322211','231121','.12111','..11..']
        ][row])
        c.mark(1,1,[RED,BONE,PINK][row],[
            ['...3..','..42..','.32.3.','.1.21.','..2...','......'],
            ['..43..','.32.32','....21','..432.','.32...','......'],
            ['..3...','.42.4.','.22.3.','..332.','...1..','......']
        ][row])
    return c.export(ROCK[0])


def pick(alt):
    c=Icon(18)
    c.grip(12)
    c.mark(5,1,RED,[
        '...3332.....','..432222....','.32111232...','31...01132..','......0123..',
        '.......0123.','........012.','.........12.','..........1.','..........1.'] if not alt else [
        '..43332.....','.3222222....','31.110132...','......1123..','.......0123.',
        '........012.','.........12.','.........12.','..........2.'])
    c.mark(10,3,ROCK,['..3.','.421','3211','.11.'])
    if alt:
        c.mark(12,5,IRON,['.3..','.43.','..32','...1'])
        c.mark(7,8,RED,['21.','.21'])
    return c.export(RED[0])


def axe(alt):
    c=Icon(18)
    c.grip(13)
    c.mark(8,2,RED,[
        '...23....','..3222...','..12223..','...12234.','....1223.',
        '....1223.','...1223..','...123...','...13....'] if not alt else [
        '.33....2.', '.123..32.', '..122332.','...12232.','...11223.',
        '...12223.','..12233..','..133....'])
    c.mark(9,3,ROCK,['.32.','4321','.21.'])
    if alt:
        c.mark(10,8,IRON,['....3.','...43.','..32..'])
    return c.export(RED[0])


def focus(alt):
    c=Icon(20)
    c.grip(12)
    if not alt:
        c.mark(10,1,WOOD,['.......2','..2...32','..31..21','.21..21.','.21.31..','.3131...', '..21....'])
        c.mark(13,2,RED,['..3.','.432','3221','121.'])
        c.mark(9,7,ROCK,['32.','.32'])
    else:
        c.mark(10,2,ROCK,['...332..','..3..32.','.3....2.','.2....1.','.22..11.','..2111..','..11....'])
        c.mark(13,4,RED,['43','21'])
        c.mark(9,8,RED,['32.','.21'])
    return c.export(WOOD[0])


def sickle(alt):
    c=Icon(20)
    c.grip(13)
    if alt:
        c.mark(5,1,BONE,['....34432....','...4322232...','..431...132..','.32......13..',
                          '.2.......12..','..........1..'])
        c.mark(10,6,TEAL,['.32.','..21'])
    else:
        c.mark(5,1,BONE,['......4......','...344332....','..43221232...','.321....12...',
                          '32.......1...','2............'])
        c.mark(10,6,TEAL,['32.','.21'])
    return c.export(BONE[0])


def hammer(alt):
    c=Icon(18)
    c.grip(11)
    c.mark(5,1,BONE,[
        '...43.......','..4432......','.443332.....','43222232....','321122232...',
        '.1..122232..','......23332.','......143321','.......1321.','........11..'] if not alt else [
        '..443.......','.4432.......','432233......','3222233.....','11..2233.4..',
        '.....123432.','......24321.','.....34321..','.....2321...','......11....'])
    c.mark(8,4,TEAL if alt else WOOD,['.32','321','11.'])
    return c.export(BONE[0])


def needle(alt):
    c=Icon(19)
    if alt:
        c.mark(3,1,BONE,['..33....','..1433..','...12343','....1232','......13'])
        c.L(BONE,2,10,5,13,9,13,12,10,15,7,16,6,17)
        c.L(BONE,4,11,5,14,9,14,12,11,15,8,16)
        c.L(TEAL,3,5,2,6,16)
        c.mark(12,8,WOOD,['32','21'])
    else:
        c.L(BONE,2,1,17,14,4)
        c.L(BONE,4,4,13,13,4)
        c.mark(12,1,BONE,['..43.','.3.32','3..2.','223..'])
        c.L(TEAL,3,14,3,16,4,16,7,14,9,14,10)
        c.mark(5,10,TEAL,['32.','.32','..1'])
    return c.export(BONE[0])


def lantern(alt):
    c=Icon(17)
    c.mark(7,1,WOOD,['.32','3.1','121','.1.'])
    c.mark(4,5,BONE,['..333..','.42122.','3211121','3.111.2','3.232.2','3.343.2',
                       '3.232.2','21...11','.32221.','...1...'])
    c.mark(6,8,TEAL,['.3.','342','221'])
    return c.export(TEAL[0])


def bell(alt):
    c=Icon(17)
    if alt:
        c.mark(7,1,WOOD,['.32','3.1','121','.1.'])
        c.mark(3,5,BRASS,['...333...','..43222..','..32112..','.3322122.','.3211121.',
                           '332212222','211111111','...22....'])
        c.mark(5,8,PINK,['32..2','21..1'])
        c.mark(6,12,PINK,['43','21'])
    else:
        c.mark(7,1,WOOD,['.32','.21','.21','321'])
        c.mark(3,5,BRASS,['...333...','..43222..','.4321121.','.3211121.','.3211121.',
                           '332212222','211111111','...22....'])
        c.mark(6,12,PINK,['32','21'])
    return c.export(WOOD[0])


def fork(alt):
    c=Icon(20)
    if alt:
        c.grip(10)
        c.mark(9,1,PINK,['......43.','.....432.','....432..','...432...','..432....',
                         '.432.....','332......','21.......'])
    else:
        c.grip(8)
        c.L(PINK,3,8,9,15,2)
        c.L(PINK,2,9,10,16,3)
        c.L(PINK,3,11,12,18,5)
        c.L(PINK,2,12,12,18,6)
        c.L(PINK,2,8,9,11,12)
        c.L(PINK,4,13,4,15,2)
        c.L(PINK,4,16,7,18,5)
    c.mark(5,9,BRASS,['3.....','23....','.23...','..23..','...23.','....21'])
    return c.export(PINK[0])


def prospector(alt):
    c=Icon(18)
    c.grip(12)
    c.mark(6,1,BRASS,[
        '...33.....','..3222....','.32.132...','21...123..','......123.',
        '.......123','.......12.'] if not alt else [
        '..332.....','.32222....','21..132...','.....123..','......132.','.......12.'])
    c.mark(9,3,ROCK,['..3.','.321','31..'])
    c.mark(12,5,PINK,['..32','.432','321.','.1..'] if not alt else ['.43.','332.','21..'])
    return c.export(WOOD[0])


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    for alt, letter in enumerate('CD'):
        board=Image.new('RGB',(4*48,3*48),'#1c1c30')
        for row,group in enumerate([
            [('Bloodshale',None),('Focus',focus),('Pick',pick),('Axe',axe)],
            [('Saintbone',None),('Lantern',lantern) if alt else ('Sickle',sickle),('Hammer',hammer),('Bow' if alt else 'Needle',needle)],
            [('Chiming',None),('Bell',bell),('Blade' if alt else 'Fork',fork),('Prospector',prospector)]
        ]):
            for col,(name,fn) in enumerate(group):
                im=fn(alt) if fn else mineral(row,alt)
                assert im.width<=42 and im.height<=42
                assert set(im.getchannel('A').tobytes())=={0,255}
                assert im.tobytes()==im.resize((im.width//2,im.height//2),0).resize(im.size,0).tobytes()
                im.save(OUT/f'{letter}_{name}.png')
                x,y=col*48,row*48
                ImageDraw.Draw(board).rounded_rectangle((x+1,y+1,x+46,y+46),5,fill='#3a4675')
                board.paste(im,(x+(48-im.width)//2,y+(48-im.height)//2),im)
                print(letter,name,im.size,len(im.getcolors())-1)
        board.save(OUT/f'{letter}_1x.png')
        board.resize((board.width*4,board.height*4),0).save(OUT/f'{letter}_4x.png')


if __name__=='__main__':
    main()
