"""Extracts the training curve of the Space Invaders agent from its TensorBoard.

Usage: python scripts/space_invaders_training.py <PPO run directory>

The run directory is, in the Clustering_Agent_Latent_Space project,
experiments/atari/space_invaders/reinforcement_learning/base/version_0/PPO_AtariRllib_.../
It must be run with a Python environment where tensorboard is installed.

Writes figures/introduction/space_invaders_training.data, with one line per
training iteration:
- steps: number of environment steps sampled since the start, in millions;
- score: mean episode return of the training episodes, converted back to the
  game score (the rewards were multiplied by reward_scale_factor in training);
- smoothed: the same score smoothed by an exponential moving average, as the
  smoothing slider of TensorBoard.
"""

import json
import sys
from pathlib import Path

from tensorboard.backend.event_processing.event_accumulator import EventAccumulator

RETURN_TAG = "ray/tune/env_runners/episode_return_mean"
STEPS_TAG = "ray/tune/num_env_steps_sampled_lifetime"
SMOOTHING = 0.98
OUTPUT = Path(__file__).resolve().parent.parent / "figures" / "introduction" / "space_invaders_training.data"


def main(run):
    scale = json.loads((run / "params.json").read_text())["env_config"]["reward_scale_factor"]
    events = EventAccumulator(str(next(run.glob("events.out.tfevents*"))), size_guidance={"scalars": 0})
    events.Reload()
    steps = {event.step: event.value for event in events.Scalars(STEPS_TAG)}
    average = None
    with open(OUTPUT, "w") as file:
        file.write("steps score smoothed\n")
        for event in events.Scalars(RETURN_TAG):
            score = event.value / scale
            average = score if average is None else SMOOTHING * average + (1 - SMOOTHING) * score
            file.write(f"{steps[event.step] / 1e6:.4f} {score:.1f} {average:.1f}\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
