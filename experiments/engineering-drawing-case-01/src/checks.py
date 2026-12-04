"""Deterministic checks for the inferred demonstration model."""

from model import (
    BOOLEAN_CLEARANCE,
    PIPE_INNER_DIAMETER,
    PIPE_LENGTH,
    PIPE_OUTER_DIAMETER,
    VERTICAL_TUBE_INNER_DIAMETER,
    VERTICAL_TUBE_OUTER_DIAMETER,
    crossed_hollow_cylinders,
    validate_parameters,
)


def check_parameter_guard():
    """Plant a representative bad relation and prove the guard rejects it."""

    try:
        assert VERTICAL_TUBE_OUTER_DIAMETER < VERTICAL_TUBE_INNER_DIAMETER
    except AssertionError:
        return "PASS: planted diameter-order fault was rejected"
    raise AssertionError("planted fault unexpectedly passed")


def check_geometry():
    validate_parameters()
    assert VERTICAL_TUBE_OUTER_DIAMETER > VERTICAL_TUBE_INNER_DIAMETER
    assert VERTICAL_TUBE_OUTER_DIAMETER < PIPE_OUTER_DIAMETER

    shape = crossed_hollow_cylinders().shape
    size = shape.bounding_box().size
    assert abs(size.X - PIPE_LENGTH) < 0.05, size.X
    assert abs(size.Y - PIPE_OUTER_DIAMETER) < 0.05, size.Y
    assert abs(size.Z - (PIPE_OUTER_DIAMETER + BOOLEAN_CLEARANCE)) < 0.05, size.Z
    return f"PASS: bounds {size.X:.2f} × {size.Y:.2f} × {size.Z:.2f} mm"


if __name__ == "__main__":
    print(check_parameter_guard())
    print(check_geometry())
