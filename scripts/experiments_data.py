"""Extracts the results of the experiments chapter of the manuscript.

Usage: python scripts/experiments_data.py <manuscript directory>

Reads figures/experiments/latent_space_curves_by_layer_depth.tex and
latent_space_curves_by_metric.tex of the manuscript, where the coordinates of
each environment are written in \\addplot commands, and writes, in
figures/experiments/ of this repository:
- curves_<depth|clusters>_<cu|as|acu>.data: one column per environment (nan
  where an environment has no value, e.g. layers 7 and 8 of Pong and Space
  Invaders), then the mean and standard deviation over the environments that
  have a value;
- <environment>_depth.data, for each environment of DETAILED_ENVIRONMENTS: for
  each layer, the mean and standard deviation across K of each metric, read
  from tables/additional_results/<environment>.tex;
- <environment>_clusters.data: each metric as a function of K at the layer that
  maximizes the average ACU in this environment, from the same table;
- behavior_reconstruction.data: the Behavior Reconstruction of each environment
  (mean and standard deviation), read from tables/experiments/behavior_reconstruction.tex.
"""

import math
import re
import sys
from pathlib import Path

ENVIRONMENTS = ["breakout", "marioBros", "msPacman", "pong", "spaceInvaders", "surround"]
METRICS = {"cu": "\\gls{cu}", "as": "\\gls{as}", "acu": "\\gls{acu}"}
# Environments detailed in the slides, with the layer that maximizes their
# average ACU (manuscript, tables/experiments/latent_space_best_layer.tex).
DETAILED_ENVIRONMENTS = {"mario_bros": "3", "space_invaders": "4"}
OUTPUT = Path(__file__).resolve().parent.parent / "figures" / "experiments"


def read_axes(path):
    """Coordinates of each environment, and trend line, for each metric."""
    text = path.read_text()
    axes = {}
    for block in text.split("\\begin{axis}")[1:]:
        block = block.split("\\end{axis}")[0]
        metric = next(name for name, label in METRICS.items() if f"ylabel={{{label}}}" in block)
        curves = {}
        for environment, coordinates in re.findall(r"color=(\w+)Color.*?coordinates \{(.*?)\}", block, re.S):
            curves[environment] = {
                int(x): float(y) for x, y in re.findall(r"\(([\d.]+),\s*(-?[\d.]+)\)", coordinates)
            }
        trend = re.search(r"\{(-?[\d.]+)\*x\+?(-?[\d.]+)\}", block)
        axes[metric] = (curves, (float(trend.group(1)), float(trend.group(2))) if trend else None)
    return axes


def write_curves(name, curves):
    xs = sorted({x for values in curves.values() for x in values})
    with open(OUTPUT / f"curves_{name}.data", "w") as file:
        file.write("x " + " ".join(ENVIRONMENTS) + " mean std\n")
        for x in xs:
            values = [curves[environment].get(x, math.nan) for environment in ENVIRONMENTS]
            # Over the environments that have a value (four at layers 7 and 8)
            known = [value for value in values if not math.isnan(value)]
            mean = sum(known) / len(known)
            std = math.sqrt(sum((value - mean) ** 2 for value in known) / len(known))
            row = [f"{value:.3f}" for value in values + [mean, std]]
            file.write(f"{x} " + " ".join(row) + "\n")


def read_environment_tables(path):
    """For each metric, the values across K and the mean and standard deviation of each layer."""
    tables = {}
    for block in path.read_text().split("\\ClusterKTable")[1:]:
        metric = next((name for name in METRICS if f"{{{name}_" in block), None)
        if metric is None:
            continue
        rows = {}
        for layer, cells in re.findall(r"^\s*(\w+)\s*&(.*)\\\\\s*$", block, re.M):
            values = [float(value) for value in re.findall(r"\\CellText\{([\d.-]+)\}", cells)]
            mean, std = re.search(r"\\MeanCell\{([\d.-]+)\}\{([\d.-]+)\}", cells).groups()
            rows[layer] = (values, float(mean), float(std))
        tables[metric] = rows
    return tables


def write_detailed_environment(path, environment, best_layer):
    tables = read_environment_tables(path)
    layers = list(tables["cu"])
    with open(OUTPUT / f"{environment}_depth.data", "w") as file:
        file.write("x " + " ".join(f"{metric} {metric}_std" for metric in METRICS) + "\n")
        for x, layer in enumerate(layers, start=1):
            row = [f"{tables[metric][layer][1]:.2f} {tables[metric][layer][2]:.2f}" for metric in METRICS]
            file.write(f"{x} " + " ".join(row) + "\n")
    with open(OUTPUT / f"{environment}_clusters.data", "w") as file:
        file.write("x " + " ".join(METRICS) + "\n")
        columns = [tables[metric][best_layer][0] for metric in METRICS]
        for k, values in enumerate(zip(*columns), start=2):
            file.write(f"{k} " + " ".join(f"{value:.2f}" for value in values) + "\n")
    print(f"{environment}: layers {layers}, {len(columns[0])} values of K at layer {best_layer}")


def write_behavior_reconstruction(path):
    rows = re.findall(r"\\(\w+)Name\s*&\s*([\d.]+)\s*\$\\pm\$([\d.]+)", path.read_text())
    with open(OUTPUT / "behavior_reconstruction.data", "w") as file:
        file.write("index environment mean std\n")
        for index, (environment, mean, std) in enumerate(rows):
            file.write(f"{index} {environment} {mean} {std}\n")
    print(f"Behavior Reconstruction: {len(rows)} environments")


def main():
    write_behavior_reconstruction(Path(sys.argv[1]) / "tables" / "experiments" / "behavior_reconstruction.tex")
    for environment, best_layer in DETAILED_ENVIRONMENTS.items():
        tables = Path(sys.argv[1]) / "tables" / "additional_results" / f"{environment}.tex"
        write_detailed_environment(tables, environment, best_layer)
    figures = Path(sys.argv[1]) / "figures" / "experiments"
    depth = read_axes(figures / "latent_space_curves_by_layer_depth.tex")
    clusters = read_axes(figures / "latent_space_curves_by_metric.tex")

    for metric, (curves, _) in depth.items():
        write_curves(f"depth_{metric}", curves)
    for metric, (curves, _) in clusters.items():
        write_curves(f"clusters_{metric}", curves)
        missing = [env for env in ENVIRONMENTS if len(curves[env]) != 19]
        print(f"{metric}: mean over {len(ENVIRONMENTS)} environments, incomplete: {missing}")


if __name__ == "__main__":
    main()
