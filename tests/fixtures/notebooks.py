"""Fixture notebooks, built at test time.

They are not stored as .ipynb files because the repo's nbstripout filter
would strip the outputs of the executed fixture on commit, and the checker
would then have nothing to catch.
"""

import copy

from tools import notebooks as nbt


def clean(pipeline: str = "blm") -> dict:
    return nbt.build_notebook(pipeline, "01_census", "01_daily_counts")


def executed(pipeline: str = "blm") -> dict:
    """What Colab hands back after Run all: outputs, counts and Colab metadata."""
    nb = copy.deepcopy(clean(pipeline))
    count = 0
    for cell in nb["cells"]:
        cell["metadata"]["colab"] = {"base_uri": "https://localhost:8080/"}
        if cell["cell_type"] == "code":
            count += 1
            cell["execution_count"] = count
            cell["metadata"]["outputId"] = f"out-{count}"
            cell["metadata"]["executionInfo"] = {"status": "ok", "user": {"displayName": "Someone", "userId": "1"}}
            cell["outputs"] = [{"name": "stdout", "output_type": "stream", "text": ["a line of output\n"]}]
    # Colab sometimes stores a source as one string.
    nb["cells"][0]["source"] = "".join(nb["cells"][0]["source"])
    nb["metadata"]["colab"]["collapsed_sections"] = []
    nb["metadata"]["accelerator"] = "GPU"
    return nb
