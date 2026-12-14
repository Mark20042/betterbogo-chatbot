import tomllib
from dataclasses import dataclass


@dataclass(frozen=True)
class Hotline:
    id: str
    title: str
    numbers: tuple[str, ...]
    note: str


@dataclass(frozen=True)
class Hotlines:
    source_url: str
    guide_url: str
    lines: tuple[Hotline, ...]


def load(path: str = "data/hotlines.toml") -> Hotlines:
    """Read the Contact-page card. The ask route does not serve it yet."""
    with open(path, "rb") as handle:
        raw = tomllib.load(handle)
    rows = raw.get("lines") or []
    if not rows:
        raise SystemExit(f"{path} has no hotline lines")
    lines = tuple(
        Hotline(
            id=row["id"],
            title=row["title"],
            numbers=tuple(row["numbers"]),
            note=row["note"],
        )
        for row in rows
    )
    return Hotlines(
        source_url=raw["source_url"],
        guide_url=raw["guide_url"],
        lines=lines,
    )
