"""Sample a silent straight-alpha PNG layer on the caller's presentation clock."""
from fractions import Fraction
from math import ceil
from pathlib import Path
from typing import Sequence

from PIL import Image


class Layer:
    def __init__(self, frames: Sequence[Path], size: tuple[int, int],
                 start: Fraction, end: Fraction, fps: Fraction):
        if not 0 <= start < end or fps <= 0:
            raise ValueError("Invalid layer clock")
        self.frames = tuple(frames)
        if len(frames) != ceil((end - start) * fps):
            raise ValueError("Frame count does not match layer duration")
        self.size, self.start, self.end, self.fps = size, start, end, fps

    def composite(self, base: Image.Image, pts: Fraction) -> Image.Image:
        if base.size != self.size or base.mode != "RGB":
            raise ValueError("Expected an RGB frame matching the layer")
        if not self.start <= pts < self.end:
            return base
        index = int((pts - self.start) * self.fps)
        with Image.open(self.frames[index]) as overlay:
            return Image.alpha_composite(base.convert("RGBA"), overlay).convert("RGB")
