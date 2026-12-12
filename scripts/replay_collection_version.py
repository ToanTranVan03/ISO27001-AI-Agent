"""Load an immutable historical graph in memory for an isolated snapshot experiment."""

import argparse
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from unittest.mock import patch

import agent_core
from scripts import compare_collection_strategies as experiment


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sha", required=True)
    parser.add_argument("--locked-input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repeats", type=int, choices=(1, 2, 3), default=2)
    args = parser.parse_args()
    sha = subprocess.check_output(
        ["git", "rev-parse", "--verify", args.sha + "^{commit}"], text=True
    ).strip()
    modules = {}
    for name in ("react_collection", "graph_builder"):
        source = subprocess.check_output(
            ["git", "show", f"{sha}:agent_core/{name}.py"], text=True, encoding="utf8"
        )
        module = ModuleType("agent_core." + name)
        module.__package__ = "agent_core"
        exec(compile(source, f"{sha}:agent_core/{name}.py", "exec"), module.__dict__)
        modules[name] = module
    with (
        patch.dict(sys.modules, {"agent_core.react_collection": modules["react_collection"]}),
        patch.object(agent_core, "react_collection", modules["react_collection"]),
        patch.object(experiment, "react_collection", modules["react_collection"]),
        patch.object(experiment, "graph_builder", modules["graph_builder"]),
    ):
        experiment.run(args.output, args.repeats, args.locked_input, True)
        experiment.summarize(args.output)
    (args.output / "application-sha.txt").write_text(sha)


if __name__ == "__main__":
    main()
