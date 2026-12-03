"""Headless, in-memory inspection and simulation of the Studio ink detector.

This service never changes source bytes or a Studio document. Apply/restore affect
only this session's configuration; callers decide how to persist it.
"""
from dataclasses import asdict, dataclass, replace
from hashlib import sha256
import io
import numpy as np
from PIL import Image
from .image import decode_rgba, magenta_ink_mask, magenta_ink_mask_v2
from .models import TraceOptions


@dataclass(frozen=True)
class MagentaConfig:
    detector: str = 'classic'
    sensitivity: int = 50
    amplitude: float = 15
    minimum: float = 20
    luminance: float | None = None

    def validate(self):
        TraceOptions(magenta_detector=self.detector, magenta_sensitivity=self.sensitivity,
                     magenta_amplitude=self.amplitude, magenta_minimum=self.minimum,
                     magenta_luminance=self.luminance)
        return self


class MagentaInspection:
    def __init__(self, source: bytes, source_name: str = '', config: MagentaConfig | None = None):
        self._rgba = decode_rgba(source, 16_000_000)
        self._alpha = self._rgba[..., 3].astype(np.float32) / 255
        self._rgb = self._rgba[..., :3].astype(np.float32) * self._alpha[..., None] + 255 * (1 - self._alpha[..., None])
        self.provenance = {'name': source_name, 'sha256': sha256(source).hexdigest(),
                           'width': self._rgba.shape[1], 'height': self._rgba.shape[0]}
        self._config = (config or MagentaConfig()).validate()
        self._previous = None

    def configuration(self):
        return asdict(self._config)

    def apply(self, config: MagentaConfig):
        config.validate()
        self._previous, self._config = self._config, config
        return self.configuration()

    def restore(self):
        if self._previous is None:
            raise ValueError('No previous configuration')
        self._config, self._previous = self._previous, self._config
        return self.configuration()

    def _region(self, box=None):
        h, w = self._alpha.shape
        x0, y0, x1, y1 = (0, 0, w, h) if box is None else box
        if not all(type(v) is int for v in (x0, y0, x1, y1)) or not (0 <= x0 < x1 <= w and 0 <= y0 < y1 <= h):
            raise ValueError('Invalid region')
        return self._rgb[y0:y1, x0:x1], self._alpha[y0:y1, x0:x1]

    def inspect(self, box=None):
        rgb, alpha = self._region(box)
        return {'box': box or (0, 0, self.provenance['width'], self.provenance['height']),
                'pixels': int(alpha.size), 'visible': int((alpha > 0).sum()),
                'rgb_mean': rgb.mean(axis=(0, 1)).tolist(),
                'rgb_min': rgb.min(axis=(0, 1)).tolist(), 'rgb_max': rgb.max(axis=(0, 1)).tolist()}

    def pixel(self, x, y):
        rgb, alpha = self._region((x, y, x + 1, y + 1))
        return {'x': x, 'y': y, 'rgba_source': self._rgba[y, x].tolist(),
                'rgb_composite': rgb[0, 0].tolist(), 'alpha': float(alpha[0, 0])}

    def mask_png(self, mask):
        mask = np.asarray(mask, dtype=bool)
        if mask.shape != self._alpha.shape:
            raise ValueError('Mask dimensions do not match')
        out = io.BytesIO()
        Image.fromarray((~mask * 255).astype(np.uint8)).save(out, format='PNG')
        return out.getvalue()

    def distribution(self, box=None, bins=16):
        if type(bins) is not int or not 1 <= bins <= 256:
            raise ValueError('bins must be between 1 and 256')
        rgb, alpha = self._region(box)
        rgb = rgb[alpha > 0]
        return {'bins': bins, 'range': [0, 255], 'channels': [np.histogram(rgb[:, i], bins=bins, range=(0, 255))[0].tolist() for i in range(3)]}

    def simulate(self, config: MagentaConfig | None = None):
        c = (config or self._config).validate()
        mask = (magenta_ink_mask(self._rgb, self._alpha, c.sensitivity) if c.detector == 'classic' else
                magenta_ink_mask_v2(self._rgb, self._alpha, c.amplitude, c.minimum, c.luminance))
        return {'provenance': dict(self.provenance), 'configuration': asdict(c), 'mask': mask}

    def overlay_png(self, mask):
        mask = np.asarray(mask, dtype=bool)
        if mask.shape != self._alpha.shape:
            raise ValueError('Mask dimensions do not match')
        base = np.clip(np.rint(self._rgb), 0, 255).astype(np.uint8)
        base[mask] = np.rint(base[mask] * .5 + np.array([0, 200, 255]) * .5).astype(np.uint8)
        out = io.BytesIO(); Image.fromarray(base).save(out, format='PNG'); return out.getvalue()

    @staticmethod
    def compare(first, second):
        a, b = np.asarray(first, dtype=bool), np.asarray(second, dtype=bool)
        if a.shape != b.shape:
            raise ValueError('Mask dimensions do not match')
        return {'first': int(a.sum()), 'second': int(b.sum()), 'intersection': int((a & b).sum()),
                'only_first': int((a & ~b).sum()), 'only_second': int((b & ~a).sum())}
