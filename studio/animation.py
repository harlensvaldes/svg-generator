"""Encode bounded, same-sized browser-rendered frames as an animated GIF."""

import io
from PIL import Image, UnidentifiedImageError

MAX_FRAMES = 200
MAX_FRAME_SIDE = 640
MAX_FRAME_BYTES = 4 * 1024 * 1024
MAX_TOTAL_BYTES = 64 * 1024 * 1024
MAX_TOTAL_PIXELS = 82_000_000


def encode_gif(payloads, fps):
    if not 1 <= fps <= 20 or not 2 <= len(payloads) <= MAX_FRAMES:
        raise ValueError("Número de fotogramas o velocidad no válidos.")
    if sum(map(len, payloads)) > MAX_TOTAL_BYTES:
        raise ValueError("La animación supera el tamaño permitido.")
    frames = []
    size = None
    try:
        for payload in payloads:
            if not payload or len(payload) > MAX_FRAME_BYTES:
                raise ValueError("Fotograma vacío o demasiado grande.")
            with Image.open(io.BytesIO(payload)) as image:
                if image.format != "PNG" or max(image.size) > MAX_FRAME_SIDE or min(image.size) < 1:
                    raise ValueError("El fotograma no es un PNG válido o excede la resolución permitida.")
                if size is None:
                    size = image.size
                    if size[0] * size[1] * len(payloads) > MAX_TOTAL_PIXELS:
                        raise ValueError("La animación supera la resolución permitida.")
                if image.size != size:
                    raise ValueError("Los fotogramas deben tener el mismo tamaño.")
                frames.append(image.convert("RGB"))
        output = io.BytesIO()
        frames[0].save(output, format="GIF", save_all=True, append_images=frames[1:],
                       duration=round(1000 / fps), loop=0, optimize=False, disposal=2)
        return output.getvalue()
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as error:
        raise ValueError("No se pudo leer un fotograma de la animación.") from error
    finally:
        for frame in frames:
            frame.close()
