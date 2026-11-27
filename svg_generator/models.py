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
    shadows: bool = False
    shadow_color: str = "#333333"
    shadow_spacing: float = 6.0
    shadow_strength: float = 0.65
    shadow_light_angle: float = 225.0
    shadow_light_elevation: float = 45.0
    shadows_only: bool = False
    pupils: str = "trace"

    def __post_init__(self):
        if self.pupils not in ("trace", "circles"):
            raise ValueError("pupils must be 'trace' or 'circles'")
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
        for name in ("shadows", "shadows_only"):
            if type(getattr(self, name)) is not bool:
                raise ValueError(f"{name} must be a boolean")
        if not isinstance(self.shadow_color, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", self.shadow_color):
            raise ValueError("shadow_color must be a six-digit hex color")
        for name in ("shadow_spacing", "shadow_strength", "shadow_light_angle", "shadow_light_elevation"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, Real) or not math.isfinite(value):
                raise ValueError(f"{name} must be a finite number")
        if self.shadow_spacing <= 0:
            raise ValueError("shadow_spacing must be positive")
        if not 0 <= self.shadow_strength <= 1:
            raise ValueError("shadow_strength must be between 0 and 1")
        if not 0 < self.shadow_light_elevation <= 90:
            raise ValueError("shadow_light_elevation must be greater than 0 and at most 90")


Point = tuple[float, float]


@dataclass(frozen=True)
class Stroke:
    points: tuple[Point, ...]
    width: float
    color: str
    closed: bool = False
    identifier: str = ""
    circle: tuple[float, float, float] | None = None

    @property
    def start(self) -> Point:
        return self.points[0]

    @property
    def end(self) -> Point:
        return self.points[-1]

    @property
    def length(self) -> float:
        if self.circle is not None:
            return 2 * math.pi * self.circle[2]
        return sum(math.dist(a, b) for a, b in zip(self.points, self.points[1:]))


@dataclass(frozen=True)
class TraceResult:
    svg: str
    strokes: tuple[Stroke, ...]
    width: int
    height: int
    report: dict
    warnings: tuple[str, ...]
    shadow_strokes: tuple[Stroke, ...] = ()
