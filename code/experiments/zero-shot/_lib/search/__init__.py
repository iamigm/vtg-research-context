"""Event tree, probability budget and temporal mode search experiments."""

from pathlib import Path


class MovedOutputError(RuntimeError):
    """An archived launcher would write outside its current run."""


def check_snapshot_output(run):
    """Reject only known old destinations before handing off to archived code."""
    run = Path(run)
    if run.name == "end_to_end":
        # Only historical flat completion snapshots use the parent's frozen core.
        core = run / "code/probability_completion_core.py"
        if not core.is_file() or "from probability_budget_core import" not in core.read_text():
            return
        run = run.parent
    for name, family in (("probability_budget_core.py", "probability_budget"),
                         ("temporal_mode_cumulative_scope.py", "temporal_mode_search")):
        script = run / "code" / name
        if not script.is_file():
            continue
        previous = f"artifacts/runs/rollout/{family}/"
        if any(line.startswith(("OUT=", "FAMILY=")) and previous in line
               for line in script.read_text().replace(" ", "").splitlines()):
            raise MovedOutputError(
                f"{script} targets {previous}, but the run moved to {run}. "
                "Refusing to start a second output directory. The snapshot is unchanged."
            )
