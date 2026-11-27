"""Export a self-contained, static basic-stroke SVG."""

from .geometry import number, path_data


def serialize(strokes, width, height, tolerance):
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="{width}px" height="{height}px" viewBox="0 0 {width} {height}">']
    for stroke in strokes:
        radius = stroke.width / 2
        data = path_data(stroke.points, tolerance, (radius, radius, width - radius, height - radius))
        lines.append(f'  <path id="{stroke.identifier}" d="{data}" fill="none" stroke="{stroke.color}" stroke-width="{number(stroke.width)}" stroke-linecap="round" stroke-linejoin="round"/>')
    lines.append("</svg>")
    return "\n".join(lines) + "\n"
