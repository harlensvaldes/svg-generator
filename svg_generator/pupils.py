"""Conservative, optional circular reconstruction of compact pupil components."""

from dataclasses import dataclass
import math

import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import convex_hull_image

from .models import Stroke


MAX_COMPONENT_SIDE = 256
MAX_CANDIDATES = 2048
MAX_WHITE_COMPONENTS = 8192


@dataclass(frozen=True)
class PupilResult:
    mask: np.ndarray
    strokes: tuple[Stroke, ...]
    report: dict
    warnings: tuple[str, ...]


def _disc(cx, cy, radius, color, identifier):
    # The swept circular stroke covers a disc: centreline radius R/2, width R.
    r = radius / 2
    return Stroke(((cx+r,cy),(cx-r,cy),(cx+r,cy)), radius, color,
                  closed=True, identifier=identifier, circle=(cx,cy,r))


def _highlight(hull, gray, cx, cy, radius, origin, ink_luminance):
    x0, y0 = origin
    ys, xs = np.indices(hull.shape, dtype=float)
    xs += x0 + 0.5
    ys += y0 + 0.5
    inner = (xs-cx)**2 + (ys-cy)**2 < (radius*0.85)**2
    bright = hull & inner & (gray > ink_luminance + 0.62*(255-ink_luminance))
    # A large central white region belongs to a ring/button, not a pupil glint.
    if bright.sum() > hull.sum()*0.22:
        return None, False
    labels, count = ndi.label(bright, structure=np.ones((3,3)))
    if not count:
        return None, True
    areas = np.bincount(labels.ravel())
    index = int(np.argmax(areas[1:])) + 1
    selected = labels == index
    weights = np.maximum(1, gray[selected]-ink_luminance)
    hx, hy = float(np.average(xs[selected],weights=weights)), float(np.average(ys[selected],weights=weights))
    if math.dist((cx,cy),(hx,hy)) < radius*0.25:
        # A centred hole is ambiguous with a button. Prefer a missed pupil to
        # altering a non-eye object; selected glints must be visibly offset.
        return None, False
    hr = min(math.sqrt(int(selected.sum())/math.pi), radius-math.dist((cx,cy),(hx,hy))-0.1)
    return ((hx,hy,hr) if hr > 0.2 else None), True


def _local_enclosure(foreground, component, cx, cy, radius):
    """An open eye still needs an outline in most directions, not just a dot."""
    angles = np.arange(16)*math.tau/16
    distances = np.linspace(radius*1.15,radius*6,128)
    xs = np.rint(cx + np.cos(angles)[:,None]*distances - 0.5).astype(int)
    ys = np.rint(cy + np.sin(angles)[:,None]*distances - 0.5).astype(int)
    height,width = foreground.shape
    inside = (xs >= 0) & (xs < width) & (ys >= 0) & (ys < height)
    labels = foreground[np.clip(ys,0,height-1),np.clip(xs,0,width-1)]
    hits = np.any(inside & (labels != 0) & (labels != component),axis=1)
    return np.count_nonzero(hits) >= 10


def reconstruct_pupils(prepared) -> PupilResult:
    """Return a separate tracing mask plus ordered pupil/highlight stroke pairs.

    Detection requires compact dark components in bounded white eye regions.
    A confidently enclosed eye can support a neighboring, partially open eye.
    No coordinates or object-specific labels are used.
    """
    mask = prepared.mask
    foreground, count = ndi.label(mask, structure=np.ones((3,3)))
    background, white_count = ndi.label(~mask)
    base_report = {"method":"compact-eye-context-v1","count":0,"highlight_count":0,
                   "candidate_count":0,"candidate_limit":MAX_CANDIDATES,
                   "component_count":count,"component_limit":MAX_CANDIDATES,
                   "analyzed_component_count":0,"white_component_count":white_count,
                   "white_component_limit":MAX_WHITE_COMPONENTS,
                   "max_component_side":MAX_COMPONENT_SIDE,"truncated":False,"details":[]}
    if white_count > MAX_WHITE_COMPONENTS:
        base_report["truncated"] = True
        return PupilResult(mask,(),base_report,
                           ("Circular pupil white-component limit exceeded; detection skipped on this fragmented image.",))
    exterior = set(np.unique(np.concatenate((background[0],background[-1],background[:,0],background[:,-1]))))
    objects = ndi.find_objects(foreground,max_label=min(count,MAX_CANDIDATES))
    white_objects = ndi.find_objects(background)
    white_areas = np.bincount(background.ravel())
    candidates = []
    truncated = count > MAX_CANDIDATES
    for index, bounds in enumerate(objects,1):
        if bounds is None:
            continue
        ys, xs = bounds
        height, width = ys.stop-ys.start, xs.stop-xs.start
        if not (4 <= min(width,height) and max(width,height) <= MAX_COMPONENT_SIDE
                and 0.6 <= width/height <= 1.65):
            continue
        y0,y1 = max(0,ys.start-1),min(prepared.height,ys.stop+1)
        x0,x1 = max(0,xs.start-1),min(prepared.width,xs.stop+1)
        region = foreground[y0:y1,x0:x1] == index
        area = int(region.sum())
        if area < 20 or area/(width*height) < 0.4:
            continue
        neighbors = ndi.binary_dilation(region) & ~mask[y0:y1,x0:x1]
        ids, contacts = np.unique(background[y0:y1,x0:x1][neighbors],return_counts=True)
        if not len(ids):
            continue
        white = int(ids[np.argmax(contacts)])
        if white == 0:
            continue
        wy, wx = white_objects[white-1]
        ww, wh = wx.stop-wx.start, wy.stop-wy.start
        bounded = white not in exterior
        if bounded and (ww > width*8 or wh > height*6):
            continue
        hull = convex_hull_image(region)
        hull_area = int(hull.sum())
        if area/hull_area < 0.55:
            continue
        if bounded and (white_areas[white]+hull_area)/(ww*wh) > 0.94:
            # A square/rectangular enclosure is insufficient eye evidence,
            # even if a genuine eye happens to be nearby.
            continue
        hy,hx = np.nonzero(hull)
        cx,cy = float(hx.mean()+x0+0.5),float(hy.mean()+y0+0.5)
        radius = math.sqrt(hull_area/math.pi)
        if not bounded and not _local_enclosure(foreground,index,cx,cy,radius):
            continue
        if not (radius < cx < prepared.width-radius and radius < cy < prepared.height-radius):
            continue
        # A fitted disc must not paint over a different original component.
        by0,by1 = max(0,int(cy-radius)),min(prepared.height,math.ceil(cy+radius))
        bx0,bx1 = max(0,int(cx-radius)),min(prepared.width,math.ceil(cx+radius))
        yy,xx = np.ogrid[by0:by1,bx0:bx1]
        disc = (xx+0.5-cx)**2 + (yy+0.5-cy)**2 <= radius**2
        other = mask[by0:by1,bx0:bx1] & (foreground[by0:by1,bx0:bx1] != index)
        if np.any(disc & other):
            continue
        highlight, suitable = _highlight(hull,prepared.gray[y0:y1,x0:x1],cx,cy,radius,
                                         (x0,y0),prepared.ink_luminance)
        if not suitable:
            continue
        anchor = (bounded and 1.25*width <= ww <= 5*width and 1.1*height <= wh <= 5*height
                  and white_areas[white] >= hull_area*0.6)
        candidates.append({"index":index,"bounds":(y0,y1,x0,x1),"region":region,
                           "center":(cx,cy),"radius":radius,"highlight":highlight,"anchor":anchor})
    selected = []
    anchors = [candidate for candidate in candidates if candidate["anchor"]]
    for candidate in candidates:
        cx,cy = candidate["center"]
        radius = candidate["radius"]
        supported = candidate["anchor"]
        if not supported:
            for other in anchors:
                ox,oy = other["center"]
                size = max(radius,other["radius"])
                if (0.55 <= radius/other["radius"] <= 1.8
                        and abs(cy-oy) <= size*1.5 and size*2 <= abs(cx-ox) <= size*10):
                    supported = True
                    break
        if supported:
            selected.append(candidate)
    selected.sort(key=lambda candidate:(candidate["center"][1],candidate["center"][0],candidate["index"]))
    clean = mask.copy() if selected else mask
    strokes, details = [], []
    for i,candidate in enumerate(selected,1):
        y0,y1,x0,x1 = candidate["bounds"]
        clean[y0:y1,x0:x1][candidate["region"]] = False
        cx,cy = candidate["center"]
        radius = candidate["radius"]
        strokes.append(_disc(cx,cy,radius,prepared.color,f"pupil-{i:04d}"))
        highlight = candidate["highlight"]
        if highlight is not None:
            strokes.append(_disc(*highlight,"#ffffff",f"pupil-highlight-{i:04d}"))
        details.append({"center":[cx,cy],"radius":radius,
                        "highlight":list(highlight) if highlight is not None else None})
    notices = []
    if truncated:
        notices.append("Circular pupil candidate limit reached; some components were not analyzed.")
    report = {**base_report,"count":len(selected),
              "highlight_count":sum(item["highlight"] is not None for item in details),
              "candidate_count":len(candidates),"analyzed_component_count":len(objects),
              "truncated":truncated,"details":details}
    return PupilResult(clean,tuple(strokes),report,tuple(notices))
