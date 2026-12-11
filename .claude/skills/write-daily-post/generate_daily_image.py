#!/usr/bin/env python3
"""Generate an accompanying image for a Daily Post via the Gemini API.
Usage:
    python3 .claude/skills/write-daily-post/generate_daily_image.py \
        <post_text_file> [output_path]
    python3 <this file> --svg <svg> <png>
The second form calls no API: it renders an SVG drawn by hand (when the API
gives no image) to a PNG of the same size, with qlmanage (macOS).
Reads GEMINI_API_KEY from a local .env file (repo root, gitignored) or the
environment. Never prints the key. The image is saved at SIZE x SIZE pixels
(sips on macOS, else Pillow).
"""

import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile

MODEL = "gemini-2.5-flash-image"
SIZE = 512
PROMPT_PREFIX = (
    "Could you make me an image about this? Please check spelling errors. "
    "Minimal text. "
    "Do not write function names or code in the image: describe them in plain words."
)


def load_env(path):
    env = {}
    if not os.path.isfile(path):
        return env
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    return env


class NoImage(Exception):
    """The API answered with an error or with no image."""


def build_payload(prompt):
    return {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["IMAGE"],  # else it may answer text only
            "imageConfig": {"aspectRatio": "1:1"},
        },
    }


def resize_square(path, size=SIZE):
    """Center-crops the image at path to a square, scaled to size x size."""
    if shutil.which("sips"):

        def sips(*args):
            return subprocess.run(
                ["sips", *args, path], capture_output=True, text=True, check=True
            ).stdout

        out = sips("-g", "pixelWidth", "-g", "pixelHeight")
        w = int(out.split("pixelWidth:")[1].split()[0])
        h = int(out.split("pixelHeight:")[1].split()[0])
        side = str(min(w, h))
        sips("-c", side, side)
        sips("-z", str(size), str(size), "-s", "format", "png")
        return
    from PIL import Image  # only where there is no sips

    with Image.open(path) as img:
        side = min(img.size)
        left, top = (img.width - side) // 2, (img.height - side) // 2
        box = (left, top, left + side, top + side)
        img.crop(box).resize((size, size)).save(path, "PNG")


def render_svg(svg_path, png_path, size=SIZE):
    """Renders the SVG to a square PNG of size x size (qlmanage, macOS)."""
    tmp = tempfile.mkdtemp()
    try:
        subprocess.run(
            ["qlmanage", "-t", "-s", str(size), "-o", tmp, svg_path],
            capture_output=True,
            check=True,
        )
        name = os.path.basename(svg_path) + ".png"
        shutil.move(os.path.join(tmp, name), png_path)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    resize_square(png_path, size)


def post_json(url, headers, payload):
    """POSTs the payload with curl; the keys go in through stdin, never argv."""
    config = "".join(f'header = "{h}"\n' for h in headers)
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as body:
        json.dump(payload, body)
    try:
        result = subprocess.run(
            [
                "curl",
                "-sS",
                url,
                "-K",
                "-",
                "-H",
                "Content-Type: application/json",
                "-d",
                f"@{body.name}",
            ],
            input=config,
            capture_output=True,
            text=True,
        )
    finally:
        os.unlink(body.name)
    if result.returncode != 0:
        raise NoImage(f"curl failed: {result.stderr.strip()}")
    try:
        return json.loads(result.stdout)
    except ValueError:
        raise NoImage(f"not JSON: {result.stdout[:300]}") from None


def gemini_image(prompt, api_key):
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{MODEL}:generateContent"
    )
    data = post_json(url, [f"x-goog-api-key: {api_key}"], build_payload(prompt))
    if "error" in data:
        raise NoImage(f"error: {json.dumps(data['error'])[:500]}")
    for candidate in data.get("candidates", []):
        for part in candidate.get("content", {}).get("parts", []):
            if "inlineData" in part:
                return base64.b64decode(part["inlineData"]["data"])
    raise NoImage(f"no image in the answer: {json.dumps(data)[:500]}")


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "--svg":
        render_svg(sys.argv[2], sys.argv[3])
        print(sys.argv[3])
        return
    if len(sys.argv) < 2:
        print(
            "Usage: generate_daily_image.py <post_text_file> [output_path]",
            file=sys.stderr,
        )
        sys.exit(1)

    post_path = sys.argv[1]
    out_path = sys.argv[2] if len(sys.argv) > 2 else "/tmp/daily-post-image.png"

    here = os.path.abspath(__file__)
    repo_root = here
    for _ in range(4):  # <repo>/.claude/skills/write-daily-post/<this file>
        repo_root = os.path.dirname(repo_root)
    env = load_env(os.path.join(repo_root, ".env"))
    api_key = env.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY not found in .env or environment.", file=sys.stderr)
        sys.exit(1)

    with open(post_path) as f:
        prompt = f"{PROMPT_PREFIX}\n\n{f.read().strip()}"

    try:
        img_bytes = gemini_image(prompt, api_key)
    except NoImage as e:
        print(f"Gemini gave no image ({e})", file=sys.stderr)
        sys.exit(1)
    with open(out_path, "wb") as f:
        f.write(img_bytes)
    resize_square(out_path)
    print(out_path)


if __name__ == "__main__":
    main()
