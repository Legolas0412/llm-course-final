"""Standing exports for the case-study model."""

from pathlib import Path

from cad import model

from model import crossed_hollow_cylinders


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "deliverables" / "engineering-drawing-case-01" / "models"


if __name__ == "__main__":
    handle = crossed_hollow_cylinders()
    model.export(handle, OUT / "crossed_hollow_cylinders.step")
    model.export(
        handle,
        OUT / "crossed_hollow_cylinders.glb",
        OUT / "crossed_hollow_cylinders.stl",
        tolerance=0.05,
        angle=8,
    )
