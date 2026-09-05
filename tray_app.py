import subprocess
from pathlib import Path

import pystray
from PIL import Image, ImageDraw
from pystray import MenuItem as Item


def _create_image(size=64):
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.ellipse((6, 6, size - 6, size - 6), fill=(30, 144, 255, 255))
    draw.text((size // 3, size // 4), "J", fill=(255, 255, 255, 255))
    return image


def main():
    root = Path(__file__).resolve().parent
    bat = root / "start_jarvis.bat"
    proc = {"p": None}

    def start(_icon, _item):
        if proc["p"] and proc["p"].poll() is None:
            return
        proc["p"] = subprocess.Popen([str(bat)], cwd=str(root), shell=True)

    def stop(_icon, _item):
        if proc["p"] and proc["p"].poll() is None:
            proc["p"].terminate()

    def quit_app(icon, _item):
        stop(icon, _item)
        icon.stop()

    icon = pystray.Icon(
        "Jarvis",
        _create_image(),
        "Jarvis",
        menu=pystray.Menu(
            Item("Start", start, default=True),
            Item("Stop", stop),
            Item("Quit", quit_app),
        ),
    )

    start(icon, None)
    icon.run()


if __name__ == "__main__":
    main()

