"""Draws an illustrative heatmap on the Space Invaders observation.

Usage: python scripts/space_invaders_heatmap.py

The heatmap is not computed from a trained agent: it is a sum of Gaussian
spots placed by hand on the elements that a good agent should look at before
firing (the cannon, the column of aliens right above it, the bullet). It
illustrates what a saliency method produces, like the activations of the
"deep_policy" frame, which are drawn at random.

It also draws the observation perturbed as in Greydanus et al. (2018): the
observation is blurred inside a Gaussian mask, here placed on an alien of the
column right above the cannon.

Reads figures/environments/space_invaders_observation_1.png and writes
figures/explainability/space_invaders_heatmap.png and
figures/explainability/space_invaders_perturbed.png.
"""

from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "figures/environments/space_invaders_observation_1.png"
TARGET = ROOT / "figures/explainability/space_invaders_heatmap.png"
PERTURBED = ROOT / "figures/explainability/space_invaders_perturbed.png"

# Perturbation: blur radius, and Gaussian mask (x, y, sigma) in pixels.
BLUR_RADIUS = 8
MASK = (76, 137, 16)

# Gaussian spots, in pixels of the 304 x 400 observation: (x, y, sigma, weight).
SPOTS = [
    (71, 360, 18, 1.0),   # the cannon
    (76, 172, 20, 0.9),   # the lowest alien right above the cannon
    (76, 137, 16, 0.55),  # the aliens above it, in the same column
    (76, 102, 14, 0.35),
    (76, 265, 22, 0.35),  # the line of fire between the cannon and the aliens
    (134, 330, 12, 0.3),  # the bullet
]

# Maximum opacity of the heatmap, reached where it is the hottest.
MAXIMUM_OPACITY = 0.8


def jet(values):
    """Jet colormap (blue, cyan, yellow, red) of values in [0, 1], in [0, 255]."""
    red = np.clip(1.5 - np.abs(4 * values - 3), 0, 1)
    green = np.clip(1.5 - np.abs(4 * values - 2), 0, 1)
    blue = np.clip(1.5 - np.abs(4 * values - 1), 0, 1)
    return np.stack([red, green, blue], axis=-1) * 255


def perturb(image, x, y):
    """Blurs the observation inside the Gaussian mask, as Greydanus et al."""
    observation = np.asarray(image, dtype=float)
    blurred = np.asarray(image.filter(ImageFilter.GaussianBlur(BLUR_RADIUS)), dtype=float)
    center_x, center_y, sigma = MASK
    mask = np.exp(-((x - center_x) ** 2 + (y - center_y) ** 2) / (2 * sigma**2))[..., None]
    return (1 - mask) * observation + mask * blurred


def main():
    image = Image.open(SOURCE).convert("RGB")
    observation = np.asarray(image, dtype=float)
    height, width, _ = observation.shape
    y, x = np.mgrid[0:height, 0:width]

    heat = np.zeros((height, width))
    for center_x, center_y, sigma, weight in SPOTS:
        heat += weight * np.exp(-((x - center_x) ** 2 + (y - center_y) ** 2) / (2 * sigma**2))
    heat /= heat.max()

    opacity = (MAXIMUM_OPACITY * heat)[..., None]
    blended = (1 - opacity) * observation + opacity * jet(heat)

    TARGET.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(blended.round().astype(np.uint8)).save(TARGET)
    Image.fromarray(perturb(image, x, y).round().astype(np.uint8)).save(PERTURBED)


if __name__ == "__main__":
    main()
