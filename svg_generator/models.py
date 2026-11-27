"""Public conversion options and data contracts."""

from dataclasses import dataclass
import math
from numbers import Real
import re


class ConversionError(ValueError):
    """The input cannot be converted with the requested options."""


@dataclass(frozen=True)
class TraceOptions:
    threshold: int | None = None
    stroke_color: str | None = None
    stroke_width: float | None = None
    simplify_tolerance: float = 0.65
    max_pixels: int = 16_000_000

    def __post_init__(self):
        if self.threshold is not None and (
            type(self.threshold) is not int or not 0 <= self.threshold <= 255
        ):
            raise ValueError("threshold must be an integer between 0 and 255")
        if self.stroke_color is not None and (
            not isinstance(self.stroke_color, str)
            or not re.fullmatch(r"#[0-9a-fA-F]{6}", self.stroke_color)
        ):
            raise ValueError("stroke_color must be a six-digit hex color, e.g. #183449")
        for name, minimum, inclusive in (
            ("stroke_width", 0, False), ("simplify_tolerance", 0, True)
        ):
            value = getattr(self, name)
            if value is None and name == "stroke_width":
                continue
            if (isinstance(value, bool) or not isinstance(value, Real)
                    or not math.isfinite(value)
                    or (value < minimum if inclusive else value <= minimum)):
                raise ValueError(f"{name} must be finite and {'nonnegative' if inclusive else 'positive'}")
        if type(self.max_pixels) is not int or self.max_pixels <= 0:
            raise ValueError("max_pixels must be a positive integer")


Point = tuple[float, float]


@dataclass(frozen=True)
class Stroke:
    points: tuple[Point, ...]
    width: float
    color: str
    closed: bool = False
    identifier: str = ""

    @property
    def start(self) -> Point:
        return self.points[0]

    @property
    def end(self) -> Point:
        return self.points[-1]

    @property
    def length(self) -> float:
        return sum(math.dist(a, b) for a, b in zip(self.points, self.points[1:]))


@dataclass(frozen=True)
class TraceResult:
    svg: str
    strokes: tuple[Stroke, ...]
    width: int
    height: int
    report: dict
    warnings: tuple[str, ...]
