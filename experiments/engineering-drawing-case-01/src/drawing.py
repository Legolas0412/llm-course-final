"""A dimensioned first-angle drawing derived from the case-study model."""

from pathlib import Path

from cad.eng_drawing import Sheet, eng_drawing

from model import (
    PIPE_INNER_DIAMETER,
    PIPE_OUTER_DIAMETER,
    VERTICAL_TUBE_INNER_DIAMETER,
    VERTICAL_TUBE_OUTER_DIAMETER,
    crossed_hollow_cylinders,
)


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "deliverables" / "engineering-drawing-case-01" / "drawings" / "case-01-drawing.pdf"


@eng_drawing(out=str(OUT))
def case_01_drawing():
    part = crossed_hollow_cylinders().shape
    sheet = Sheet(
        "A3",
        scale=1.5,
        title="CROSSED HOLLOW CYLINDERS (DEMONSTRATION)",
        part_number="CASE-01",
        revision="A",
        author="CHENG QIHANG",
        projection="FIRST ANGLE",
        notes=["DIMENSIONS ARE ASSUMED FROM IMAGE PROPORTIONS FOR DEMONSTRATION ONLY."],
    )
    top, front, right, iso = sheet.three_views(part, iso=True, gap=28)
    top.overall()
    right.diameter((0, 0, 0), PIPE_OUTER_DIAMETER / 2)
    right.diameter((0, 0, 0), PIPE_INNER_DIAMETER / 2, angle=220)
    top.diameter((0, 0, 0), VERTICAL_TUBE_OUTER_DIAMETER / 2)
    top.diameter((0, 0, 0), VERTICAL_TUBE_INNER_DIAMETER / 2, angle=220)
    return sheet


if __name__ == "__main__":
    case_01_drawing()
