"""Build review GIFs from the existing concept poses. Run with Python 3 and Pillow.

Only the full sequences composite the v3 projectile art. All dimensions below
are preview pixels, independent of Terraria's native sprite and hitbox sizes.
"""
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageSequence

BASE = Path(__file__).resolve().parents[2] / "Assets/Previews/GroundedConcepts"
OUTPUT = BASE / "GIF_v6"
BG = (25, 22, 29)
CANVAS = (720, 360)
FLOOR = 315
FLAME = (188, 144)
EMIT = {"Acolyte": range(2, 7), "Moth": range(3, 7)}
# Register the different source sheets once per action. Never resize individual
# poses to their bounding boxes, which would cancel breathing and wing travel.
# Each entry gives the source crop width and height.
SHEETS = {
    "Acolyte": {"idle": (300, 360), "move": (296, 360), "attack": (302, 388)},
    "Root": {"idle": (400, 310), "move": (300, 206), "attack": (300, 195)},
}
TIMES = {
    "Acolyte": {
        "idle": [180] * 8,
        "move": [150, 130, 120, 150, 120, 120, 140, 160],
        "attack": [140, 140, 140, 140, 210, 140, 140, 140],
    },
    "Root": {
        "idle": [210] * 8,
        "move": [160, 140, 150, 180, 150, 150, 180, 160],
        "attack": [160, 160, 220, 70, 90, 110, 150, 180],
    },
    "Moth": {
        "idle": [120, 100, 90, 100, 120, 100, 90, 100],
        "move": [90, 80, 70, 80, 90, 80, 70, 80],
        "attack": [120, 120, 150, 180, 180, 180, 180, 120],
    },
}


def register(mob, action, i, src):
    if mob == "Acolyte":
        # Outer edge of the staff foot. Retain the slight forward placement
        # during the stride, but remove drift in the casting sequence.
        x, y = {
            "idle": (285, 389),
            "move": (312, 365),
            "attack": ((334, 333, 334, 335)[i % 4], 394),
        }[action]
        w, h = SHEETS[mob][action]
        return src.crop((x - w + 35, y - h, x + 35, y)), (224, 279), (36, FLOOR - 279)
    if mob == "Root":
        # The second source row of the strike sits seven pixels higher.
        x, y = {
            "idle": (245, 359), "move": (198, 245),
            "attack": (198, 232 if i < 4 else 225),
        }[action]
        w, h = SHEETS[mob][action]
        # Include both reaching roots beyond the registration rectangle.
        left = x - w // 2
        pad = round(w / 20)
        crop = src.crop((left - pad, y - h, left + w + pad, y))
        return crop, (352, 232), (16, FLOOR - 232)
    # Centre of the flame immediately above the wick in each original pose.
    if action == "idle":
        # The idle contact sheet has a thin dark border on three edges.
        src = src.crop((20, 20, 420, 400))
        x, y = 262 - 20, 129 - 20
        size = (248, 236)
        shift = (0, 1, 2, 1, 0, -1, -2, -1)[i]
    else:
        size = (257, 343)
        if action == "move":
            x = (167, 177, 180, 181, 178, 178, 176, 172)[i]
            y = (130, 131, 135, 136, 126, 124, 125, 115)[i]
            shift = (0, 3, 5, 3, 0, -3, -5, -3)[i]
        else:
            x = (167, 171, 168, 170, 170, 171, 171, 168)[i]
            y = (117, 115, 113, 114, 111, 114, 112, 117)[i]
            shift = 0
    pos = FLAME[0] - round(x * size[0] / src.width), FLAME[1] + shift - round(y * size[1] / src.height)
    return src, size, pos


def body(mob, action, i, src):
    # Work from the dominant backdrop colour instead of sampling a corner
    # (the idle moth has a dark border). Preserve the black linework.
    bg = max(src.getcolors(65536))[1]
    src, size, pos = register(mob, action, i, src.convert("RGBA"))
    src = src.resize(size, Image.Resampling.NEAREST)
    rgb = src.convert("RGB")
    delta = ImageChops.difference(rgb, Image.new("RGB", size, bg))
    mask = delta.convert("L").point(lambda x: 255 if x > 5 else 0)
    mask = ImageChops.multiply(mask, src.getchannel("A"))
    out = Image.new("RGB", CANVAS, BG)
    out.paste(rgb, pos, mask)
    return out


def effect(name, size):
    with Image.open(BASE / "GIF_v3/Projectiles" / f"{name}.png") as src:
        box = src.getchannel("A").point(lambda x: 255 if x > 30 else 0).getbbox()
        art = src.convert("RGBA").crop(box)
    art.thumbnail(size, Image.Resampling.NEAREST, reducing_gap=None)
    return art


def overlay(frame, art, xy, opacity):
    alpha = art.getchannel("A").point(lambda x: round(x * opacity))
    frame.paste(art, xy, alpha)


def cast(frame, beam, tick):
    # One diamond per 42px repeat. Preserve the circular seal and arrowhead
    # at every length. The join lies on a straight stretch of gold.
    repeats = (0, 1, 2, 4, 6, 7, 7, 7, 7, 7, 7)[tick]
    pulse = (0.72, 0.88, 1, 0.95, 0.87, 0.93, 1, 0.94, 0.82, 0.58, 0.24)[tick]
    # The source seal is centred at (40,47). Pin it to the staff bell.
    x, y = 241 - 40, 113 - 47
    head = 92
    tail = head + 7 * 42
    overlay(frame, beam.crop((0, 0, head, beam.height)), (x, y), pulse)
    for n in range(repeats):
        start = head + 42 * n
        shimmer = 0.94 + 0.06 * math.cos((tick - n) * 1.3)
        overlay(frame, beam.crop((start, 0, start + 42, beam.height)), (x + start, y), pulse * shimmer)
    overlay(frame, beam.crop((tail, 0, beam.width, beam.height)), (x + head + repeats * 42, y), pulse)


def sparks(ember):
    # Pivot around the luminous core, not the midpoint of the long tail.
    pivot = Image.new("RGBA", (144, 144))
    pivot.paste(ember, (72 - 68, 72 - 11))
    return [(math.radians(a), pivot.rotate(-a, Image.Resampling.NEAREST)) for a in (-30, 0, 30)]


def fire(frame, trio, tick):
    distance = tick * 20
    # Grow a single spark before splitting, so the three tails cannot fan
    # out behind the flame at launch. Fade before reaching the top edge.
    for angle, spark in (trio[1:2] if tick == 0 else trio):
        x = FLAME[0] + round(distance * math.cos(angle))
        y = FLAME[1] + round(distance * math.sin(angle))
        scale = (0.32, 0.48, 0.68, 0.86)[tick] if tick < 4 else 1
        radius = round(72 * scale)
        art = spark.resize((2 * radius, 2 * radius), Image.Resampling.NEAREST)
        overlay(frame, art, (x - radius, y - radius), min(1, (12 - tick) / 3))


def save(name, frames, durations):
    assert len(frames) == len(durations) and all(t % 10 == 0 for t in durations)
    # One shared palette across the sequence avoids GIF colour flicker.
    atlas = Image.new("RGB", (CANVAS[0], CANVAS[1] * len(frames)))
    for i, frame in enumerate(frames):
        atlas.paste(frame, (0, CANVAS[1] * i))
    palette = atlas.quantize(colors=256)
    indexed = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    path = OUTPUT / f"{name}.gif"
    indexed[0].save(path, save_all=True, append_images=indexed[1:], duration=durations,
                    loop=0, disposal=1, optimize=False)
    with Image.open(path) as check:
        assert check.n_frames == len(frames) and check.info["loop"] == 0
        for i, f in enumerate(ImageSequence.Iterator(check)):
            assert f.info["duration"] == durations[i]
            rgb = f.convert("RGB")
            delta = ImageChops.difference(rgb, Image.new("RGB", CANVAS, rgb.getpixel((0, 0))))
            x0, y0, x1, y1 = delta.convert("L").point(lambda x: 255 if x > 12 else 0).getbbox()
            assert min(x0, y0, CANVAS[0] - x1, CANVAS[1] - y1) > 10, (name, i)
            if not name.startswith("Moth"):
                assert y1 == FLOOR, (name, i, y1)
        print(name, check.n_frames, "frames", sum(durations), "ms")


def main():
    OUTPUT.mkdir(exist_ok=True)
    beam = effect("Acolyte_beam", (450, 112))
    trio = sparks(effect("Moth_ember", (78, 41)))
    for mob, timing in TIMES.items():
        actions = {}
        for action, durations in timing.items():
            with Image.open(BASE / "GIF_v2" / f"{mob}_{action}.gif") as src:
                frames = [body(mob, action, i, f.convert("RGB"))
                          for i, f in enumerate(ImageSequence.Iterator(src))]
            save(f"{mob}_{action}", frames, durations)
            actions[action] = frames
        combined, delays = [], []
        for action in ("idle", "move", "attack", "idle"):
            tick = 0
            for i, frame in enumerate(actions[action]):
                duration = timing[action][i]
                if action == "attack" and i in EMIT.get(mob, ()):
                    interval = 70 if mob == "Acolyte" else 60
                    assert duration % interval == 0
                    for _ in range(duration // interval):
                        scene = frame.copy()
                        if mob == "Acolyte":
                            cast(scene, beam, tick)
                        else:
                            fire(scene, trio, tick)
                        combined.append(scene)
                        delays.append(interval)
                        tick += 1
                else:
                    combined.append(frame)
                    delays.append(duration)
        save(f"{mob}_full", combined, delays)


if __name__ == "__main__":
    main()
