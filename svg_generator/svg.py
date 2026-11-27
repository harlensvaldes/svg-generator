"""Export a self-contained, static basic-stroke SVG."""

from .geometry import number, path_data


def serialize(strokes, width, height, tolerance):
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="{width}px" height="{height}px" viewBox="0 0 {width} {height}">']
    for stroke in strokes:
        radius = stroke.width / 2
        if stroke.circle is not None:
            cx,cy,r = stroke.circle
            # Exact circular arcs: positive-length basic strokes, no fill.
            pair = lambda x,y: f"{x:.9g} {y:.9g}"
            data = (f"M {pair(cx+r,cy)} A {r:.9g} {r:.9g} 0 1 0 {pair(cx-r,cy)} "
                    f"A {r:.9g} {r:.9g} 0 1 0 {pair(cx+r,cy)} Z")
        else:
            data = path_data(stroke.points, tolerance, (radius, radius, width - radius, height - radius))
        serialized_width = f"{stroke.width:.9g}" if stroke.circle is not None else number(stroke.width)
        role = ' data-outline="outer"' if stroke.outer else ''
        lines.append(f'  <path id="{stroke.identifier}"{role} d="{data}" fill="none" stroke="{stroke.color}" stroke-width="{serialized_width}" stroke-linecap="round" stroke-linejoin="round"/>')
    lines.append("</svg>")
    return "\n".join(lines) + "\n"
