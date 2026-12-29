"""Record live CLI demo outputs into docs/demo/demo.mp4, demo.gif, and manifest.json."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DEMO_DIR = ROOT / "docs" / "demo"


def _mono_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    ):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _render_frame(title: str, cmd: str, output: str, exit_code: int) -> Image.Image:
    img = Image.new("RGB", (1120, 640), (30, 25, 42))
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 0, 1120, 52), fill=(62, 50, 86))
    draw.text((24, 15), title, fill=(250, 248, 253), font=_mono_font(18))
    badge_color = (168, 59, 84) if exit_code != 0 else (76, 122, 86)
    draw.rounded_rectangle((960, 10, 1096, 42), radius=8, fill=badge_color)
    draw.text((978, 16), f"exit: {exit_code}", fill=(250, 248, 253), font=_mono_font(15))

    y = 74
    draw.text((24, y), f"$ {cmd}", fill=(208, 192, 238), font=_mono_font(16))
    y += 32
    font = _mono_font(14)
    for line in output.splitlines()[:26]:
        draw.text((24, y), line[:114], fill=(242, 237, 250), font=font)
        y += 20
    return img


def main() -> int:
    DEMO_DIR.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")

    steps_spec = [
        (
            "Step 1/3: Cohort Profitability Cliff Audit Gate",
            ["python3", "-m", "cohort_cliff", "audit"],
        ),
        (
            "Step 2/3: Quarterly Cohort Unit Economics Scorecard",
            ["python3", "-m", "cohort_cliff", "cohorts"],
        ),
        (
            "Step 3/3: SQLite Cohort Contribution Parity Check",
            ["python3", "-m", "cohort_cliff", "reconcile"],
        ),
    ]

    frames: list[Image.Image] = []
    manifest_steps = []
    for title, cmd in steps_spec:
        res = subprocess.run(cmd, cwd=str(ROOT), env=env, capture_output=True, text=True)
        out = (res.stdout or "") + (res.stderr or "")
        frame = _render_frame(title, " ".join(cmd), out.strip(), res.returncode)
        for _ in range(3):
            frames.append(frame)
        manifest_steps.append(
            {"title": title, "command": " ".join(cmd), "exit_code": int(res.returncode)}
        )

    frames[0].save(
        DEMO_DIR / "demo.gif",
        save_all=True,
        append_images=frames[1:],
        duration=1100,
        loop=0,
        optimize=True,
    )

    with tempfile.TemporaryDirectory() as tmp:
        for idx, fr in enumerate(frames):
            fr.save(Path(tmp) / f"frame_{idx:03d}.png")
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-framerate",
                "1",
                "-i",
                str(Path(tmp) / "frame_%03d.png"),
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                str(DEMO_DIR / "demo.mp4"),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    manifest = {"frames": len(frames), "steps": manifest_steps}
    (DEMO_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print("Recorded docs/demo/demo.mp4, demo.gif, and manifest.json.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
