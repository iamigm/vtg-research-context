"""Find live experiment sources and their Result Studio deployment peers.

An archived execution may carry a flat code snapshot. Use its local copies
first when called from that snapshot. Never edit a snapshot in place.
"""
from pathlib import Path

LIB = Path(__file__).resolve().parent
TOPICS = ("rollout", "search", "attribution", "intervention")


def source_file(name, anchor=None):
    name = Path(name)
    if len(name.parts) != 1 or name.is_absolute():
        raise ValueError(name)
    if anchor:
        sibling = Path(anchor).resolve().parent / name
        if sibling.is_file():
            return sibling
    matches = [d / name for d in (LIB, *(LIB / topic for topic in TOPICS)) if (d / name).is_file()]
    if len(matches) != 1:
        raise FileNotFoundError(f"Expected one source for {name}, found {matches}")
    return matches[0]


def source_files(pattern, anchor=None):
    """Collect both inference code and the associated report generators."""
    if anchor:
        folder = Path(anchor).resolve().parent
        if not folder.is_relative_to(LIB):
            return sorted(p for p in folder.glob(pattern) if p.is_file())
    return sorted(p for d in (LIB, *(LIB / topic for topic in TOPICS))
                  for p in d.glob(pattern) if p.is_file())
