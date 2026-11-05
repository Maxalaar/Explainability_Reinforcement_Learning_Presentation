"""Share of scientific articles that use neural networks, per year and per field.

Source: OpenAlex (https://openalex.org), queried through its public API.
Usage: python scripts/neural_network_publications.py

An article uses neural networks when OpenAlex tags it with at least one of the
NEURAL_NETWORK_CONCEPTS (its concepts are not hierarchical, so a paper tagged
"Convolutional neural network" is not always tagged "Artificial neural
network"). The concept "Transformer" is left out: in OpenAlex, it is the
electrical device. Only journal articles (type:article) are counted.

The series stops in LAST_YEAR: from 2024 on, the concept tagging of OpenAlex
changes and the shares of all fields drop at once.

Writes figures/introduction/neural_network_publications.data: one year per
line, the share (in %) for all sciences and for each field of FIELDS.
"""

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

FIRST_YEAR = 1960
LAST_YEAR = 2023
NEURAL_NETWORK_CONCEPTS = [
    "C50644808",  # Artificial neural network
    "C108583219",  # Deep learning
    "C2984842247",  # Deep neural networks
    "C81363708",  # Convolutional neural network
    "C147168706",  # Recurrent neural network
    "C133488467",  # Long short term memory
    "C101738243",  # Autoencoder
    "C2988773926",  # Generative adversarial network
    "C179717631",  # Multilayer perceptron
    "C60908668",  # Perceptron
    "C155032097",  # Backpropagation
    "C192576344",  # Boltzmann machine
]
FIELDS = {
    "computer_science": "C41008148",
    "engineering": "C127413603",
    "physics": "C121332964",
    "biology": "C86803240",
    "chemistry": "C185592680",
    "medicine": "C71924100",
}
OUTPUT = Path(__file__).resolve().parent.parent / "figures" / "introduction" / "neural_network_publications.data"


def articles_per_year(*filters):
    """Number of journal articles per year matching all the filters."""
    query = urllib.parse.urlencode({
        "filter": ",".join(["type:article", *filters]),
        "group_by": "publication_year",
    })
    with urllib.request.urlopen(f"https://api.openalex.org/works?{query}") as response:
        groups = json.load(response)["group_by"]
    # The API limits filters with long OR lists to one request per second.
    time.sleep(1.5)
    return {int(group["key"]): group["count"] for group in groups}


def share_per_year(*filters):
    neural_network = articles_per_year("concepts.id:" + "|".join(NEURAL_NETWORK_CONCEPTS), *filters)
    total = articles_per_year(*filters)
    return {year: 100 * neural_network.get(year, 0) / total[year] for year in total}


def main():
    series = {"all": share_per_year()}
    for field, concept in FIELDS.items():
        series[field] = share_per_year(f"concepts.id:{concept}")

    with open(OUTPUT, "w") as file:
        file.write("year " + " ".join(series) + "\n")
        for year in range(FIRST_YEAR, LAST_YEAR + 1):
            file.write(f"{year} " + " ".join(f"{shares[year]:.4f}" for shares in series.values()) + "\n")
    print(f"{FIRST_YEAR}: {series['all'][FIRST_YEAR]:.2f} %, {LAST_YEAR}: {series['all'][LAST_YEAR]:.2f} %")


if __name__ == "__main__":
    main()
