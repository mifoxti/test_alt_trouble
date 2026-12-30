"""Motion study only. Run with Python 3 and Pillow. No game assets are written."""
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageSequence

BASE = Path(__file__).resolve().parents[2] / "Assets/Previews/GroundedConcepts"
OUTPUT = BASE / "GIF_v7"
FRAMES = 24
DELAY = 60
GROUND = 61
SIZE = 64
INK = "#180f1a"
# Local colours for hand-pixelled accents, lantern, wraps and boots.
COLORS = dict(zip("0123456789abcdefgh", [
    INK, "#301722", "#49242a", "#673335", "#8a4640", "#aa5941",
    "#d17b4e", "#f0ac61", "#ffe192", "#fff4b1", "#371628", "#632131",
    "#933042", "#c84b4e", "#32202c", "#533039", "#85504b", "#af7460",
]))


def blank():
    return Image.new("RGBA", (SIZE, SIZE))


def pixels(img, x, y, *rows):
    pen = ImageDraw.Draw(img)
    for j, row in enumerate(rows):
        for i, char in enumerate(row):
            if char != ".":
                pen.point((x + i, y + j), COLORS[char])


def source():
    # Keep one pose throughout the loop. Register it once to the native grid.
    with Image.open(BASE / "GIF_v2/Acolyte_move_source.png") as original:
        rgb = original.convert("RGB").crop((64, 40, 348, 366))
    delta = ImageChops.difference(rgb, Image.new("RGB", rgb.size, rgb.getpixel((0, 0))))
    rgb.putalpha(delta.convert("L").point(lambda p: 255 if p > 5 else 0))
    sprite = blank()
    sprite.alpha_composite(rgb.resize((52, 60), Image.Resampling.LANCZOS), (4, 2))
    sprite.putalpha(sprite.getchannel("A").point(lambda p: 255 if p > 104 else 0))
    # Restore a few high-frequency details lost in reduction.
    pixels(sprite, 34, 14, ".11..11", ".87..87", ".31..31")
    pixels(sprite, 48, 4, "67", "4356")
    pixels(sprite, 45, 6, "6", "5", "4", "3")
    pixels(sprite, 28, 4, "......7", "....6..6", "...5....7", "..6......5",
           "..4......67", ".6......6", ".4.....5", "5.....6", ".....4", "....5")
    pixels(sprite, 15, 11, "...566554", "..6...3.43", ".5.2212.3", ".462452.2",
           "14.4.53.1", "14..12.4", ".35...4", "..3554")
    pixels(sprite, 20, 36, "45554", "3...2", "2..12", "12721", "..6")
    pixels(sprite, 38, 40, ".2.", "626", "121", ".2.", ".2.")
    pixels(sprite, 31, 25, ".65", "6..4", "5..3", ".43", ".5", ".2", ".6", ".2")
    for x, y in ((17, 44), (19, 50), (23, 45), (24, 51), (26, 28), (29, 25),
                 (29, 52), (35, 51), (39, 49), (42, 48)):
        pixels(sprite, x, y, "6")
    # Cloth continuing underneath the moving pendant.
    ImageDraw.Draw(sprite).rectangle((28, 34, 36, 47), "#361e27")
    pixels(sprite, 28, 43, "e0..f...e", "0e..f...e", "ef.ef..e.", "ff.ef.ee.", "f..e..e.f")
    return sprite


def cut(sprite, vertices):
    mask = Image.new("L", sprite.size)
    ImageDraw.Draw(mask).polygon(vertices, 255)
    part = blank()
    part.paste(sprite, mask=mask)
    return part


ART = source()
HOOD = cut(ART, [(20, 2), (43, 2), (43, 17), (41, 20), (35, 19), (32, 16),
                 (26, 16), (26, 10), (20, 9)])
COAT = cut(ART, [(13, 10), (26, 10), (26, 15), (33, 16), (37, 19), (43, 18),
                 (43, 26), (40, 30), (41, 37), (45, 46), (45, 54),
                 (32, 54), (31, 57), (27, 55), (26, 53), (19, 53), (13, 55),
                 (13, 42), (18, 35), (18, 32), (23, 27), (22, 23), (13, 20)])
TAIL = cut(ART, [(5, 21), (18, 21), (24, 22), (24, 26), (18, 31), (16, 40), (5, 40)])
CROOK = cut(ART, [(44, 2), (55, 2), (55, 10), (48, 10), (47, 21), (44, 21)])
LANTERN = blank()
pixels(LANTERN, 27, 32,
       "....65...", "...6.14..", "...1.12..", "...475...", "..57963..",
       ".4656432.", "076554420", ".2000001.", ".6578763.", ".7598753.",
       ".7589853.", ".6478752.", ".4356512.", "065443320", "..2312...", "....6...")


# Contact, compression, single support, rise and return. Indices 12?14
# give double support while the trailing heel lifts around its planted toe.
BODY_Y = (0, 1, 1, 1, 0, 0, -1, -1, -1, -1, 0, 0)
BOOT_X = tuple(range(7, -8, -1)) + (-8, -8, -7, -5, -2, 1, 4, 6, 7)
LIFT = (0,) * 15 + (1, 2, 3, 3, 3, 3, 2, 1, 1)
# Positive pitch lifts the toe, negative lifts the heel.
PITCH = (1,) + (0,) * 11 + (-1, -2, -3, -3, -3, -2, -1, 0, 1, 2, 2, 1)
BOOT = ("0124320...", "04556410..", "042223420.", "0166546520", "0345354650", "0111111110")


def leg(phase, near):
    layer = blank()
    x = 28 + BOOT_X[phase]
    y = GROUND - LIFT[phase]
    pitch = PITCH[phase]
    ankle_y = y - 4 + min(0, pitch)
    knee_x = 29 + round(BOOT_X[phase] / 2) + LIFT[phase] * 2
    knee_y = 49 + BODY_Y[phase % 12] - LIFT[phase]
    pen = ImageDraw.Draw(layer)
    for dx, width, colour in ((0, 7, "0"), (0, 5, "2"), (0, 3, "3"), (-1, 1, "4")):
        pen.line([(28 + dx, 43), (knee_x + dx, knee_y), (x + dx, ankle_y + 1)],
                 COLORS[colour], width, joint="curve")
    for row in range(ankle_y - 4, ankle_y + 1, 2):
        sx = x + round((knee_x - x) * (ankle_y - row) / max(ankle_y - knee_y, 1))
        pixels(layer, sx - 2, row, "23342")
    for i in range(10):
        rise = round((i * pitch if pitch >= 0 else (i - 9) * pitch) / 9)
        pixels(layer, x - 3 + i, y - 5 - rise, *(row[i] for row in BOOT))
    if not near:
        layer = layer.point([round(i * .72) for i in range(256)] * 3 + list(range(256)))
    assert layer.getbbox()[3] == y + 1
    return layer


def cloth(layer, t, bob):
    # The loose end follows the shoulder with increasing delay towards the tip.
    for x in range(5, 25):
        d = (24 - x) / 19
        lag = (t - 1 - round(d * 3)) % 12
        shift = round(d * (BODY_Y[lag] * 2 - bob))
        layer.alpha_composite(TAIL.crop((x, 20, x + 1, 41)), (x, 20 + bob + shift))
    layer.alpha_composite(HOOD, (0, BODY_Y[(t - 1) % 12]))
    layer.alpha_composite(COAT.crop((0, 0, SIZE, 47)), (0, bob))
    # A bent knee catches the leading hem. The back pleats trail by two frames.
    swing = (t + 12) % 24 if t < 12 else t
    for x in range(13, 46):
        tug = max(0, 1 - abs(x - 37) / 8) * LIFT[swing] * .6
        drift = max(0, (25 - x) / 12) * (BODY_Y[(t - 2) % 12] - bob)
        offset = round(drift - tug) - 1
        strip = COAT.crop((x, 45, x + 1, 58))
        layer.alpha_composite(strip, (x, 45 + bob + offset))
    sway = (0, 0, -1, -1, -1, -1, -1, 0, 0, 1, 1, 1)[t % 12]
    layer.alpha_composite(LANTERN, (sway, BODY_Y[(t - 2) % 12]))

# Staff planted for the near stride, returning during the far stride.
TIP = tuple(range(56, 42, -1)) + (42, 42, 43, 45, 47, 50, 53, 55, 56, 57)
ARC = (0,) * 14 + (1, 2, 3, 3, 4, 4, 3, 2, 1, 1)


def staff(layer, t, bob):
    tip, lift = TIP[t], ARC[t]
    # The crook stays by the shoulder. The shaft pivots under the grip.
    top = 48 + round((tip - 49) * .17)
    grip_x = top + round((tip - top) * 8 / 41)
    grip_y = 28 - lift
    pen = ImageDraw.Draw(layer)
    elbow = (41, 33 + bob)
    for width, colour in ((8, "0"), (6, "e"), (4, "f"), (2, "g")):
        pen.line([(37, 28 + bob), elbow, (grip_x, grip_y)], COLORS[colour], width, joint="curve")
    pixels(layer, elbow[0] - 3, elbow[1] - 4,
           "4f...e", "33f.ef", "f22ffg", "ef12fg", ".fe1fe",
           ".ef1fe", ".ef0ee", ".fe0.e", ".e...1", ".e")
    pixels(layer, grip_x - 4, grip_y, "..e", ".gf", "4f1", "fe0", "fe", "e")
    layer.alpha_composite(CROOK, (top - 46, 2 - lift))
    for r in range(22, GROUND + 1):
        cx = top + round((tip - top) * (r - 20) / 41)
        color = {39: "1b2", 40: "bc1", 41: "4bc", 42: "134", 43: "4bb",
                 44: "3cb", 45: "13b", 60: "341", 61: "110"}.get(r, "352" if r % 6 < 4 else "342")
        pixels(layer, cx - 1, r - lift, color)
    bell = (0,) * 13 + (1, 1, 0, 0, -1, -1, -1, -1, 0, 1, 1)
    pixels(layer, top + 6, 12 - lift, "4", "6", "2")
    pixels(layer, top + 4 + bell[t], 14 - lift, "..6..", ".472.", ".761.", ".752.", "67542", "..6..")
    pixels(layer, grip_x - 2, grip_y - 3, ".4531", "476642", "621110", "456541", "311110", ".55431", "..110")


def pose(t):
    actor = blank()
    bob = BODY_Y[t % 12]
    for phase, near in (((t + 12) % 24, False), (t, True)):
        actor.alpha_composite(leg(phase, near))
    cloth(actor, t, bob)
    staff(actor, t, bob)
    x0, y0, x1, y1 = actor.getbbox()
    assert min(x0, y0, SIZE - x1) >= 1 and y1 == GROUND + 1
    # A one-pixel exterior contour separates the silhouette from the ground.
    contour = blank()
    alpha = actor.getchannel("A")
    for dx, dy in ((1, 0), (-1, 0), (0, -1), (0, 1)):
        contour.paste(INK, (dx, dy, SIZE + dx, SIZE + dy), alpha)
    contour.paste((0, 0, 0, 0), (0, GROUND + 1, SIZE, SIZE))
    contour.alpha_composite(actor)
    return contour


def scene(t):
    frame = Image.new("RGB", (96, 80), "#272330")
    pen = ImageDraw.Draw(frame)
    y = GROUND + 9
    pen.rectangle((0, y, 95, 79), "#211d27")
    pen.line((0, y, 95, y), "#655052")
    for x in range(-t - 24, 96, 24):
        pen.line((x + 2, y, x + 7, y), "#97705d")
        pen.line((x + 15, y, x + 18, y), "#483844")
        pen.line((x + 1, y + 1, x + 3, y + 3), "#392e37")
        pen.line((x + 13, y + 4, x + 15, y + 4), "#423542")
        pen.point((x + 7, y + 6), "#4d3b43")
    pen.ellipse((30, y - 2, 60, y - 1), "#18131e")
    sprite = pose(t)
    frame.paste(sprite, (16, 8), sprite)
    return frame


def scale(frame, n):
    return frame.resize((frame.width * n, frame.height * n), Image.Resampling.NEAREST)


def main():
    # Contact positions in world space must agree with the moving floor,
    # even when the heel or toe is no longer touching it.
    assert len(BOOT_X) == len(LIFT) == len(PITCH) == len(TIP) == len(ARC) == FRAMES
    for t in range(FRAMES):
        assert min(LIFT[t], LIFT[(t + 12) % FRAMES]) == 0
        if not LIFT[t]:
            assert BOOT_X[t] + t == BOOT_X[0]
        if not ARC[t]:
            assert TIP[t] + t == TIP[0]
    OUTPUT.mkdir(exist_ok=True)
    atlas = Image.new("RGB", (96 * 6, 80 * 4))
    frames = [scene(i) for i in range(FRAMES)]
    for i, frame in enumerate(frames):
        atlas.paste(frame, (96 * (i % 6), 80 * (i // 6)))
    assert len({f.tobytes() for f in map(pose, range(FRAMES))}) == FRAMES
    palette = atlas.quantize(colors=256)
    indexed = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    for n in (1, 6):
        path = OUTPUT / f"Acolyte_move_{n}x.gif"
        images = [scale(f, n) for f in indexed]
        images[0].save(path, save_all=True, append_images=images[1:], duration=DELAY,
                       loop=0, disposal=1, optimize=False)
        with Image.open(path) as gif:
            assert gif.n_frames == FRAMES
            for i, f in enumerate(ImageSequence.Iterator(gif)):
                assert f.info["duration"] == DELAY
                assert f.convert("RGB").tobytes() == images[i].convert("RGB").tobytes()
    board = Image.new("RGB", (4 * 290 + 2, 6 * 242 + 2), "#18141e")
    pen = ImageDraw.Draw(board)
    for i, frame in enumerate(indexed):
        x, y = 2 + i % 4 * 290, 2 + i // 4 * 242
        board.paste(scale(frame, 3), (x, y))
        pen.text((x + 10, y + 8), f"{i+1:02d}", fill="#ceaa93")
    board.save(OUTPUT / "Acolyte_move_frames.png")


if __name__ == "__main__":
    main()

