"""Bounded two-input endpoints for deterministic flat color transfer."""
import base64
from dataclasses import asdict
import io
import json
import math
import re
import zipfile

import numpy as np
from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import Response
from fastapi.routing import APIRoute
from PIL import Image
from starlette.concurrency import run_in_threadpool

from svg_generator.flat_color import RegionDecision, analyze_flat_color, render_flat_color
from svg_generator.flat_color_regions import MAX_BYTES, MAX_REGIONS, RegionOptions
from svg_generator.flat_color_reference import ALGORITHM_CONFIG, ReferenceOptions

class FlatColorRoute(APIRoute):
    def get_route_handler(self):
        handler = super().get_route_handler()
        async def bounded_form(request: Request):
            # Starlette's default 1 MiB field limit would reject valid decisions.
            await request.form(max_files=2, max_fields=3, max_part_size=2 * 1024 * 1024)
            return await handler(request)
        return bounded_form


router = APIRouter(prefix='/api/flat-color', route_class=FlatColorRoute)


def _json_object(text, limit, label):
    if not isinstance(text, str) or len(text.encode('utf-8')) > limit: raise ValueError(f'{label} exceeds size limit')
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result: raise ValueError('Duplicate JSON key')
            result[key] = value
        return result
    def number(value):
        result = float(value)
        if not math.isfinite(result): raise ValueError('Non-finite number')
        return result
    try: value=json.loads(text, object_pairs_hook=pairs, parse_float=number, parse_constant=number)
    except (ValueError,TypeError,RecursionError) as error: raise ValueError(f'Invalid {label}') from error
    return value


def _options(text):
    data=_json_object(text,1024*1024,'options')
    if not isinstance(data,dict) or set(data)-{'barriers','palette_size','reference_to_sketch'}: raise ValueError('Invalid options')
    return RegionOptions(barriers=data.get('barriers',[])), ReferenceOptions(palette_size=data.get('palette_size',12),reference_to_sketch=data.get('reference_to_sketch'))


def _decisions(text, count):
    values=_json_object(text,2*1024*1024,'decisions')
    if not isinstance(values,list) or len(values)>count: raise ValueError('Invalid decisions')
    if any(not isinstance(item,dict) or set(item)!={'region_id','color','status'} for item in values): raise ValueError('Invalid decisions')
    return [RegionDecision(**item) for item in values]


def _png(array):
    output=io.BytesIO();Image.fromarray(array).save(output,format='PNG');return output.getvalue()


def _base64(raw): return base64.b64encode(raw).decode('ascii')


def _analyze(sketch,reference,options):
    region_options,reference_options=_options(options)
    return analyze_flat_color(sketch,reference,region_options,reference_options)


def _manifest(proposal):
    labels=proposal.regions.labels
    image=np.stack(((labels>>16)&255,(labels>>8)&255,labels&255),axis=2).astype(np.uint8)
    return {'version':1,'proposal_hash':proposal.proposal_hash,'segmentation_hash':proposal.regions.segmentation_hash,
            'source_sha256':proposal.regions.source_sha256,'reference_sha256':proposal.reference_sha256,
            'algorithm_version':proposal.algorithm_version,'transform':proposal.transform,'edge_support':proposal.edge_support,
            'regions':[asdict(region) for region in proposal.regions.regions],
            'assignments':[asdict(assignment) for assignment in proposal.assignments],
            'options':asdict(proposal.options),'configuration':dict(ALGORITHM_CONFIG),
            'region_map_png':_base64(_png(image)),'sketch_preview_png':_base64(_png(proposal.regions.source_rgba)),
            'ineffective_barriers':proposal.regions.ineffective_barriers,
            'ineffective_barrier_indices':proposal.regions.ineffective_barrier_indices}


def _render(sketch,reference,options,decisions,expected):
    # Reject malformed/big metadata before repeating expensive image analysis.
    if not isinstance(expected, str) or not re.fullmatch(r'[0-9a-f]{64}', expected): raise ValueError('The proposal is invalid or stale')
    region_options, reference_options = _options(options)
    parsed=_decisions(decisions,MAX_REGIONS)
    proposal=analyze_flat_color(sketch,reference,region_options,reference_options)
    return render_flat_color(proposal,parsed,expected_proposal_hash=expected)


def _render_manifest(result):
    return {'composite_png':_base64(result.composite_png),'fills_png':_base64(result.fills_png),'fills_svg':_base64(result.fills_svg),'report':result.report,'result_hash':result.result_hash}


def _archive(result):
    output=io.BytesIO()
    with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr('boceto-coloreado.png',result.composite_png);archive.writestr('color.png',result.fills_png)
        archive.writestr('color.svg',result.fills_svg);archive.writestr('informe.json',json.dumps(result.report,sort_keys=True,ensure_ascii=False))
    return output.getvalue()


async def _inputs(sketch,reference):
    result=[]
    for file in (sketch,reference):
        raw=await file.read(MAX_BYTES+1)
        if len(raw)>MAX_BYTES: raise HTTPException(413,'Imagen demasiado grande')
        result.append(raw)
    return result


def _failure(error):
    return HTTPException(422,detail=str(error) or 'No se pudo procesar la transferencia de color')


@router.post('/analyze')
async def analyze(sketch: UploadFile=File(...),reference: UploadFile=File(...),options: str=Form('{}')):
    images=await _inputs(sketch,reference)
    try:
        proposal=await run_in_threadpool(_analyze,*images,options)
        return await run_in_threadpool(_manifest,proposal)
    except ValueError as error: raise _failure(error) from error


@router.post('/render')
async def render(sketch: UploadFile=File(...),reference: UploadFile=File(...),options: str=Form('{}'),decisions: str=Form(...),expected_proposal_hash: str=Form(...)):
    images=await _inputs(sketch,reference)
    try:
        result=await run_in_threadpool(_render,*images,options,decisions,expected_proposal_hash)
        return await run_in_threadpool(_render_manifest,result)
    except ValueError as error: raise _failure(error) from error


@router.post('/export')
async def export(sketch: UploadFile=File(...),reference: UploadFile=File(...),options: str=Form('{}'),decisions: str=Form(...),expected_proposal_hash: str=Form(...)):
    images=await _inputs(sketch,reference)
    try:
        result=await run_in_threadpool(_render,*images,options,decisions,expected_proposal_hash)
        body = await run_in_threadpool(_archive,result)
        return Response(body,media_type='application/zip',headers={'Content-Disposition':'attachment; filename="coloreado.zip"'})
    except ValueError as error: raise _failure(error) from error
