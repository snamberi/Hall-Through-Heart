"""Install the Claude Bridge extension into Pixelorama.

    python tools/pixelorama_bridge/install.py

Zips extension/ into %APPDATA%/pixelorama/extensions/ClaudeBridge.zip (Pixelorama
loads .zip resource packs as extensions). If Pixelorama is closed, it also
ticks the extension on in Pixelorama's config.ini; otherwise enable it by hand
in Edit > Preferences > Extensions, then restart Pixelorama.
"""
import os
import re
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "extension")
USER = os.path.join(os.environ["APPDATA"], "pixelorama")
DEST = os.path.join(USER, "extensions", "ClaudeBridge.zip")
CONFIG = os.path.join(USER, "config.ini")


def pixelorama_running():
    out = subprocess.run(["tasklist"], capture_output=True, text=True).stdout
    return "pixelorama" in out.lower()


def build_zip():
    os.makedirs(os.path.dirname(DEST), exist_ok=True)
    with zipfile.ZipFile(DEST, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(SRC):
            for name in sorted(files):
                full = os.path.join(root, name)
                z.write(full, os.path.relpath(full, SRC).replace(os.sep, "/"))
    print("installed", DEST)


def enable():
    if pixelorama_running():
        print("Pixelorama is running: enable 'Claude Bridge' in Edit > Preferences > "
              "Extensions, then restart Pixelorama.")
        return
    text = open(CONFIG, encoding="utf-8").read() if os.path.exists(CONFIG) else ""
    if re.search(r"(?m)^ClaudeBridge=true$", text):
        print("already enabled in", CONFIG)
        return
    if re.search(r"(?m)^ClaudeBridge=", text):
        text = re.sub(r"(?m)^ClaudeBridge=.*$", "ClaudeBridge=true", text)
    elif re.search(r"(?m)^\[extensions\]$", text):
        text = re.sub(r"(?m)^\[extensions\]$", "[extensions]\n\nClaudeBridge=true", text, 1)
    else:
        text = text.rstrip("\n") + "\n\n[extensions]\n\nClaudeBridge=true\n"
    with open(CONFIG, "w", encoding="utf-8") as f:
        f.write(text)
    print("enabled in", CONFIG)


if __name__ == "__main__":
    build_zip()
    if "--no-enable" not in sys.argv:
        enable()
