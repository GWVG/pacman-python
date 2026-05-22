from pathlib import Path
from PIL import ImageFont


def load_fonts() -> dict[str, ImageFont.FreeTypeFont]:
    """Load all game fonts once at startup."""
    font = "Emulogic-zrEw.ttf"
    path = Path(__file__).parent.parent / "assets" / "fonts" / font
    if not path.exists():
        raise FileNotFoundError(f"Font file not found: {path}")
    fonts = {
        "title": ImageFont.truetype(str(path), 32),
        "menu": ImageFont.truetype(str(path), 16),
        "small": ImageFont.truetype(str(path), 10),
    }
    missing = {"title", "menu", "small"} - fonts.keys()
    if missing:
        raise ValueError(f"Missing required fonts: {missing}")
    return fonts
