"""Lay out unapproved concepts for review. No sprite extraction or in-game export."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2] / "Assets/Previews/Relics"
FONT = "arial.ttf" if Path("C:/Windows/Fonts/arial.ttf").exists() else "DejaVuSans.ttf"


def render():
    board = Image.new("RGB", (1328, 714), "#17151f")
    pen = ImageDraw.Draw(board)
    for i, label in enumerate(["A    /    Ковка", "B    /    Реликвии"]):
        x = 26 + i * 650
        pen.text((x, 18), label, font=ImageFont.truetype(FONT, 26), fill="#f3d9b8")
        with Image.open(ROOT / f"Set{'AB'[i]}.png") as original:
            board.paste(original.resize((624, 416), Image.Resampling.NEAREST), (x, 64))
        with Image.open(ROOT / "Chiming.png") as original:
            # The two rows on the original sheet are separated at y=466.
            top, bottom = [(0, 466), (466, 978)][i]
            row = Image.new("RGB", (1536, 512), original.convert("RGB").getpixel((4, 4)))
            row.paste(original.crop((0, top, 1536, bottom)), (0, (512 - bottom + top) // 2))
            row.save(ROOT / f"Chiming{'AB'[i]}.png")
            board.paste(row.resize((624, 208), Image.Resampling.NEAREST), (x, 481))
    board.save(ROOT / "Compare.png")


if __name__ == "__main__":
    render()
