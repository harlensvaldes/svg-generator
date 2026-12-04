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
    layer: str = "strokes"
    color_count: int = 32
    color_background: str = "auto"
    color_format: str = "svg"
    color_fill_under_ink: bool | None = None
    color_smooth: bool = False
    shadow_format: str = "svg"
    ink_mode: str = "all"
    magenta_sensitivity: int = 50
    neutral_sensitivity: int = 50
    magenta_detector: str = "classic"
    magenta_amplitude: float = 15.0
    magenta_minimum: float = 20.0
    magenta_luminance: float | None = None
    outer_stroke_width: float | None = None
    suppress_dark_texture: bool = False
    preprocessing: str = "none"
    min_path_length: float = 0.0
    stroke_order: str = "proximity"

    def __post_init__(self):
        # A missing option chooses the new default only for color generation;
        # explicit False and non-color operations retain their existing meaning.
        if self.color_fill_under_ink is None:
            object.__setattr__(self, 'color_fill_under_ink', self.layer == 'colors')
        if self.stroke_order not in ("proximity", "standing", "width"):
            raise ValueError("stroke_order must be 'proximity', 'standing' or 'width'")
        if self.stroke_order != "proximity" and (self.layer != "strokes" or self.shadows_only):
            raise ValueError("stroke_order requires a drawing layer")
        if (isinstance(self.min_path_length, bool) or not isinstance(self.min_path_length, Real)
                or not math.isfinite(self.min_path_length) or not 0 <= self.min_path_length <= 50):
            raise ValueError("min_path_length must be finite and between 0 and 50")
        if self.min_path_length and (self.layer != "strokes" or self.shadows_only):
            raise ValueError("min_path_length requires a drawing layer")
        if self.preprocessing not in ("none", "hysteresis", "components", "sauvola", "median", "closing", "aligned_gaps", "ridge"):
            raise ValueError("invalid preprocessing method")
        if self.preprocessing != "none" and (self.layer != "strokes" or self.shadows_only):
            raise ValueError("preprocessing requires a drawing layer")
        if type(self.neutral_sensitivity) is not int or not 0 <= self.neutral_sensitivity <= 100:
            raise ValueError("neutral_sensitivity must be an integer between 0 and 100")
        if type(self.magenta_sensitivity) is not int or not 0 <= self.magenta_sensitivity <= 100:
            raise ValueError("magenta_sensitivity must be an integer between 0 and 100")
        if self.magenta_detector not in ("classic", "v2"):
            raise ValueError("invalid magenta detector")
        for name, upper in (("magenta_amplitude", 60), ("magenta_minimum", 255), ("magenta_luminance", 255)):
            value = getattr(self, name)
            if value is None and name == "magenta_luminance":
                continue
            if isinstance(value, bool) or not isinstance(value, Real) or not math.isfinite(value) or not 0 <= value <= upper:
                raise ValueError(f"{name} must be finite and between 0 and {upper}")
        if self.ink_mode not in ("all", "neutral", "magenta"):
            raise ValueError("ink_mode must be 'all', 'neutral' or 'magenta'")
        if self.pupils not in ("trace", "circles"):
            raise ValueError("pupils must be 'trace' or 'circles'")
        if self.layer not in ("strokes", "colors"):
            raise ValueError("layer must be 'strokes' or 'colors'")
        if type(self.color_count) is not int or not 2 <= self.color_count <= 256:
            raise ValueError("color_count must be an integer between 2 and 256")
        if self.color_background not in ("auto", "keep"):
            raise ValueError("color_background must be 'auto' or 'keep'")
        if self.color_format not in ("svg", "png"):
            raise ValueError("color_format must be 'svg' or 'png'")
        if self.layer != "colors" and self.color_format != "svg":
            raise ValueError("PNG output requires the colors layer")
        if self.shadow_format not in ("svg", "png"):
            raise ValueError("shadow_format must be 'svg' or 'png'")
        if self.shadow_format == "png" and (self.layer != "strokes" or not self.shadows_only):
            raise ValueError("shadow PNG requires shadows_only=True")
        if self.layer == "colors" and (self.shadows or self.shadows_only or self.pupils != "trace"):
            raise ValueError("the colors layer cannot be combined with shadows or circular pupils")
        if self.outer_stroke_width is not None and (self.layer != "strokes" or self.shadows_only):
            raise ValueError("outer_stroke_width requires a drawing layer")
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
            ("stroke_width", 0, False), ("outer_stroke_width", 0, False), ("simplify_tolerance", 0, True)
        ):
            value = getattr(self, name)
            if value is None and name in ("stroke_width", "outer_stroke_width"):
                continue
            if (isinstance(value, bool) or not isinstance(value, Real)
                    or not math.isfinite(value)
                    or (value < minimum if inclusive else value <= minimum)):
                raise ValueError(f"{name} must be finite and {'nonnegative' if inclusive else 'positive'}")
        if type(self.max_pixels) is not int or self.max_pixels <= 0:
            raise ValueError("max_pixels must be a positive integer")
        for name in ("shadows", "shadows_only", "suppress_dark_texture", "color_fill_under_ink", "color_smooth"):
            if type(getattr(self, name)) is not bool:
                raise ValueError(f"{name} must be a boolean")
        if (self.color_fill_under_ink or self.color_smooth) and self.layer != "colors":
            raise ValueError("color adjustments require a colors layer")
        if self.suppress_dark_texture and (self.layer != "strokes" or self.shadows_only):
            raise ValueError("suppress_dark_texture requires a drawing layer")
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
    outer: bool = False
    # Detected source width is kept separately when styling changes output width.
    source_width: float | None = None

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
    png: bytes | None = None
