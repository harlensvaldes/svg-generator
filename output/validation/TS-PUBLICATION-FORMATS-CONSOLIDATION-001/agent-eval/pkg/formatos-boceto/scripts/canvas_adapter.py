"""Candidate: center an opaque RGB/RGBA PNG in a minimal exact-ratio canvas."""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
from PIL import Image, ImageChops

VERSION = '0.2.0-rc.1'


def adapt(source, destination, ratio_width, ratio_height, max_pixels):
    source, destination = Path(source), Path(destination)
    if any(type(n) is not int or n <= 0 for n in (ratio_width, ratio_height)):
        raise ValueError('Ratio terms must be positive integers')
    if type(max_pixels) is not int or max_pixels <= 0:
        raise ValueError('max_pixels must be a positive integer')
    if destination.suffix.lower() != '.png':
        raise ValueError('Destination must be a new PNG file')
    original_bytes = source.read_bytes()
    original_hash = hashlib.sha256(original_bytes).hexdigest()
    with Image.open(io.BytesIO(original_bytes)) as im:
        if im.format != 'PNG' or im.mode not in ('RGB', 'RGBA') or getattr(im, 'n_frames', 1) != 1:
            raise ValueError('Only single-frame RGB or opaque RGBA PNG is supported')
        if im.getexif().get(274, 1) != 1 or any(k in im.info for k in ('transparency', 'icc_profile', 'gamma', 'chromaticity', 'srgb')):
            raise ValueError('Orientation, transparency or color-management metadata is not supported')
        w, h = im.size
        gcd = math.gcd(ratio_width, ratio_height)
        p, q = ratio_width // gcd, ratio_height // gcd
        k = max((w + p - 1) // p, (h + q - 1) // q)
        W, H = p * k, q * k
        if W * H > max_pixels:
            raise ValueError(f'Output {W}x{H} exceeds max_pixels={max_pixels}')
        if im.mode == 'RGBA' and im.getchannel('A').getextrema() != (255, 255):
            raise ValueError('Transparent input is not supported')
        im.load()
        x, y = (W - w) // 2, (H - h) // 2
        white = (255, 255, 255) if im.mode == 'RGB' else (255, 255, 255, 255)
        result = Image.new(im.mode, (W, H), white)
        result.paste(im, (x, y))
        if result.crop((x, y, x + w, y + h)).tobytes() != im.tobytes():
            raise RuntimeError('Source pixel verification failed')
        # Check each added strip, including corners, before encoding.
        strips = [(0, 0, W, y), (0, y + h, W, H), (0, y, x, y + h), (x + w, y, W, y + h)]
        for box in strips:
            if box[2] > box[0] and box[3] > box[1]:
                strip = result.crop(box)
                diff = ImageChops.difference(strip, Image.new(im.mode, strip.size, white))
                if any(channel.getbbox() is not None for channel in diff.split()):
                    raise RuntimeError('Padding verification failed')
        buffer = io.BytesIO()
        result.save(buffer, format='PNG', optimize=False)
        data = buffer.getvalue()
        with Image.open(io.BytesIO(data)) as decoded:
            decoded.load()
            if decoded.mode != im.mode or decoded.size != (W, H) or decoded.tobytes() != result.tobytes():
                raise RuntimeError('PNG round-trip verification failed')
    if source.read_bytes() != original_bytes:
        raise RuntimeError('Source changed during processing')
    # Exclusive creation prevents overwriting the original, any other file,
    # symlink target, or an earlier derivative.
    with destination.open('xb') as f:
        f.write(data)
    if destination.read_bytes() != data:
        raise RuntimeError('Written PNG differs from verified bytes')
    return {'version': VERSION, 'source': str(source), 'source_sha256': original_hash,
            'destination': str(destination), 'destination_sha256': hashlib.sha256(data).hexdigest(),
            'mode': im.mode, 'original_size': [w, h], 'output_size': [W, H], 'max_pixels': max_pixels,
            'ratio': [p, q], 'offset_xy': [x, y], 'padding_ltrb': [x, y, W-w-x, H-h-y],
            'source_rectangle_xywh': [0, 0, w, h], 'operation': 'integer translation and opaque white padding only',
            'exact_ratio_verified': W*q == H*p, 'pixels_verified': True,
            'padding_verified': True, 'png_roundtrip_verified': True,
            'source_hash_unchanged': hashlib.sha256(source.read_bytes()).hexdigest() == original_hash}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path); parser.add_argument('destination', type=Path)
    parser.add_argument('ratio_width', type=int); parser.add_argument('ratio_height', type=int)
    parser.add_argument('--max-pixels', type=int, required=True, help='Maximum output pixel budget')
    args = parser.parse_args()
    print(json.dumps(adapt(args.source, args.destination, args.ratio_width, args.ratio_height, args.max_pixels), indent=2))


if __name__ == '__main__':
    main()
