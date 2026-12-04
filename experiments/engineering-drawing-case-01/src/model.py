"""Parametric demonstration model inferred from the supplied three-view exercise.

The source image contains no dimensions.  The values below preserve the visible
proportions only; they are not claimed to be measurements from the photograph.
"""

import build123d as bd
from cad import model


PIPE_LENGTH = model.param("pipe_length", 100.0, min=80.0, max=140.0, unit="mm")
PIPE_OUTER_DIAMETER = model.param("pipe_outer_diameter", 60.0, min=40.0, max=90.0, unit="mm")
PIPE_INNER_DIAMETER = model.param("pipe_inner_diameter", 40.0, min=20.0, max=70.0, unit="mm")
VERTICAL_TUBE_OUTER_DIAMETER = model.param(
    "vertical_tube_outer_diameter", 28.0, min=18.0, max=38.0, unit="mm"
)
VERTICAL_TUBE_INNER_DIAMETER = model.param(
    "vertical_tube_inner_diameter", 16.0, min=8.0, max=24.0, unit="mm"
)
BOOLEAN_CLEARANCE = 0.4


def validate_parameters():
    assert PIPE_LENGTH > PIPE_OUTER_DIAMETER
    assert PIPE_OUTER_DIAMETER > PIPE_INNER_DIAMETER > 0
    assert VERTICAL_TUBE_OUTER_DIAMETER > VERTICAL_TUBE_INNER_DIAMETER > 0
    assert VERTICAL_TUBE_OUTER_DIAMETER < PIPE_OUTER_DIAMETER


@model
def crossed_hollow_cylinders():
    """Two orthogonal hollow cylinders with communicating bores."""

    validate_parameters()
    centre = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    outer_radius = PIPE_OUTER_DIAMETER / 2
    inner_radius = PIPE_INNER_DIAMETER / 2

    outer = bd.Cylinder(
        outer_radius,
        PIPE_LENGTH,
        align=centre,
        rotation=(0, 90, 0),
    )
    axial_bore = bd.Cylinder(
        inner_radius,
        PIPE_LENGTH + 2,
        align=centre,
        rotation=(0, 90, 0),
    )
    vertical_outer = bd.Cylinder(
        VERTICAL_TUBE_OUTER_DIAMETER / 2,
        PIPE_OUTER_DIAMETER + BOOLEAN_CLEARANCE,
        align=centre,
    )
    vertical_bore = bd.Cylinder(
        VERTICAL_TUBE_INNER_DIAMETER / 2,
        PIPE_OUTER_DIAMETER + BOOLEAN_CLEARANCE + 2,
        align=centre,
    )

    body = (outer + vertical_outer) - axial_bore - vertical_bore
    body.label = "crossed_hollow_cylinders"
    body.color = "#4f78a8"
    return body


if __name__ == "__main__":
    crossed_hollow_cylinders()
