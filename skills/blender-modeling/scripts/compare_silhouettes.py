"""Compare aligned transparent renders in Blender's Python. Inputs are never resized."""

import argparse
import json
import sys
from pathlib import Path

import bpy
import numpy as np

def read_mask(path):
  image = bpy.data.images.load(str(path), check_existing=False)
  try:
    width, height = image.size
    pixels = np.empty(width * height * 4, dtype=np.float32)
    image.pixels.foreach_get(pixels)
    alpha = pixels.reshape(height, width, 4)[:, :, 3]
    mask = alpha >= 0.5
    if not mask.any() or mask.all():
      raise ValueError(
        f"{path}: expected visible subject and transparent background"
      )
    return mask
  finally:
    bpy.data.images.remove(image)

def describe(mask):
  rows, cols = np.nonzero(mask)
  height, width = mask.shape
  left = int(cols.min())
  right = int(cols.max())
  bottom = int(rows.min())
  top = int(rows.max())
  clipped = left == 0 or bottom == 0 or right == width - 1 or top == height - 1
  return {
    "pixels": int(mask.sum()),
    "bounds_xyxy_bottom_left": [left, bottom, right, top],
    "touches_frame": clipped
  }

def save_overlay(path, reference, candidate):
  height, width = reference.shape
  pixels = np.zeros((height, width, 4), dtype=np.float32)
  pixels[:, :, 3] = 1.0
  pixels[reference & candidate] = (0.65, 0.65, 0.65, 1)
  pixels[reference & ~candidate] = (1, 0.05, 0.01, 1)
  pixels[candidate & ~reference] = (0.01, 0.45, 1, 1)
  image = bpy.data.images.new("Contour comparison", width=width, height=height)
  try:
    image.pixels.foreach_set(pixels.ravel())
    image.file_format = "PNG"
    image.filepath_raw = str(path)
    image.save()
  finally:
    bpy.data.images.remove(image)

def main():
  parser = argparse.ArgumentParser(description=__doc__)
  parser.add_argument("reference", type=Path)
  parser.add_argument("candidate", type=Path)
  parser.add_argument("overlay", type=Path)
  args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
  path = args.overlay.resolve()
  if path.suffix.lower() != ".png" or path.exists():
    raise ValueError("Choose a new PNG path for the overlay")
  reference = read_mask(args.reference.resolve())
  candidate = read_mask(args.candidate.resolve())
  if reference.shape != candidate.shape:
    raise ValueError("Both inputs must have identical dimensions")
  intersection = int((reference & candidate).sum())
  union = int((reference | candidate).sum())
  report = {
    "reference": describe(reference),
    "candidate": describe(candidate),
    "iou": intersection / union,
    "missing_px": int((reference & ~candidate).sum()),
    "extra_px": int((candidate & ~reference).sum()),
    "overlay": str(path)
  }
  save_overlay(path, reference, candidate)
  print(json.dumps(report, ensure_ascii=False))

if __name__ == "__main__":
  main()
