"""Build the two looping film reels from the studios' published artwork."""

from io import BytesIO
from pathlib import Path
from subprocess import check_output

from PIL import Image, ImageDraw, ImageFont, ImageOps


FILMS = [
    (
        "Avengers: Doomsday",
        "Pre-production · Rapid post-visualisation for masked character appearance",
        "https://lumiere-a.akamaihd.net/v1/images/pp_avengersdoomsday_marvel_banner_desktop_3c5198a2.jpeg?region=0,0,2048,878&width=1536",
    ),
    (
        "Sinners",
        "2026 Academy Award nomination · Visual Effects",
        "https://www.rsp.com.au/wp-content/uploads/resized/2025/06/e3ae8be61e5196b986e387f513007630_1280x720-1080x600-c-default.jpg",
    ),
    (
        "Allianz: Care Never Gives Up",
        "2026 AEAF Special Merit Award · Commercials VFX",
        "https://www.rsp.com.au/wp-content/uploads/resized/2026/07/adrift_aa150_comp_comp_v024.1104_1-1080x600-c-default.jpg",
    ),
    (
        "Apex",
        "Feature film",
        "https://www.rsp.com.au/wp-content/uploads/resized/2026/04/Untitled-1-01-01-1080x600-c-default.jpg",
    ),
    (
        "War Machine",
        "Feature film",
        "https://www.rsp.com.au/wp-content/uploads/resized/2026/03/WAM-01-1080x600-c-default.jpg",
    ),
    (
        "The Bluff",
        "Feature film",
        "https://www.rsp.com.au/wp-content/uploads/resized/2026/03/Bluff-01-1080x600-c-default.jpg",
    ),
    (
        "Monarch: Legacy of Monsters",
        "Television · Season 2",
        "https://www.rsp.com.au/wp-content/uploads/resized/2026/03/Untitled-design-2-1080x600-c-default.jpg",
    ),
]

WIDTH, HEIGHT = 760, 448
ART_HEIGHT = 323
FRAME_DURATION_MS = 4000

THEMES = {
    "film-reel.gif": {
        "background": "#ffffff", "caption": "#f6f8fa", "border": "#d1d9e0",
        "text": "#1f2328", "muted": "#59636e", "accent": "#0969da",
    },
    "film-reel-dark.gif": {
        "background": "#0d1117", "caption": "#151b23", "border": "#30363d",
        "text": "#f0f6fc", "muted": "#9198a1", "accent": "#4493f8",
    },
}


def font(size, bold=False):
    candidates = (
        ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "DejaVuSans-Bold.ttf")
        if bold else
        ("/System/Library/Fonts/Supplemental/Arial.ttf", "DejaVuSans.ttf")
    )
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    raise RuntimeError("Install Arial or DejaVu Sans to render the film reel.")


def download_artwork(url):
    content = check_output(["curl", "--fail", "--silent", "--show-error", "--location", "--max-time", "30", url])
    with Image.open(BytesIO(content)) as image:
        return ImageOps.fit(
            image.convert("RGB"), (WIDTH - 2, ART_HEIGHT),
            Image.Resampling.LANCZOS, centering=(0.5, 0.22),
        )


def render_frame(index, artwork, theme):
    title, description, _ = FILMS[index]
    frame = Image.new("RGB", (WIDTH, HEIGHT), theme["background"])
    panel = Image.new("RGB", (WIDTH - 2, HEIGHT - 2), theme["caption"])
    panel.paste(artwork, (0, 0))
    draw = ImageDraw.Draw(panel)
    center = panel.width / 2
    draw.text((center, 350), title, font=font(31, bold=True), fill=theme["text"], anchor="mm")
    description_font = font(23)
    if draw.textlength(description, font=description_font) > panel.width - 36:
        first, second = description.split(" · ", 1)
        draw.text((center, 379), first, font=description_font, fill=theme["muted"], anchor="mm")
        draw.text((center, 405), second, font=description_font, fill=theme["muted"], anchor="mm")
    else:
        draw.text((center, 389), description, font=description_font, fill=theme["muted"], anchor="mm")

    widths = [20 if position == index else 8 for position in range(len(FILMS))]
    x = (panel.width - sum(widths) - 7 * (len(widths) - 1)) / 2
    for position, width in enumerate(widths):
        color = theme["accent"] if position == index else theme["border"]
        draw.rounded_rectangle((x, 428, x + width, 436), radius=4, fill=color)
        x += width + 7

    mask = Image.new("L", panel.size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, panel.width - 1, panel.height - 1), radius=10, fill=255)
    frame.paste(panel, (1, 1), mask)
    ImageDraw.Draw(frame).rounded_rectangle((0, 0, WIDTH - 1, HEIGHT - 1), radius=11, outline=theme["border"])
    return frame.quantize(colors=256, method=Image.Quantize.MEDIANCUT)


def main():
    assets = Path(__file__).resolve().parent.parent / "assets"
    artwork = [download_artwork(url) for _, _, url in FILMS]
    for filename, theme in THEMES.items():
        frames = [render_frame(index, image, theme) for index, image in enumerate(artwork)]
        frames[0].save(
            assets / filename, save_all=True, append_images=frames[1:],
            duration=FRAME_DURATION_MS, loop=0, disposal=2, optimize=True,
        )


if __name__ == "__main__":
    main()
