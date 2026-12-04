"""Bounded local PNG-to-MP4 jobs; artwork and scheduling live in the browser."""
import atexit
import io
from fractions import Fraction
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
import time
import uuid
from urllib.parse import urlsplit

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse
from PIL import Image, UnidentifiedImageError
from starlette.background import BackgroundTask
from starlette.concurrency import run_in_threadpool
from starlette.requests import ClientDisconnect

router = APIRouter(prefix='/api/professional-video')
ROOT = Path(__file__).resolve().parent.parent
MAX_BYTES = 64 * 1024 * 1024
MAX_OUTPUT = 2 * 1024**3
MIN_FREE = 512 * 1024**2
TTL = 300
jobs = {}
jobs_lock = threading.Lock()


def binary(name):
    configured = os.environ.get('TRAZO_' + name.upper())
    local = ROOT / '.work' / 'ffmpeg-local' / (name + ('.exe' if os.name == 'nt' else ''))
    return configured or (str(local) if local.is_file() else shutil.which(name))


def capabilities():
    ffmpeg, ffprobe = binary('ffmpeg'), binary('ffprobe')
    try:
        version = subprocess.run([ffmpeg, '-version'], capture_output=True, text=True, timeout=10, check=True).stdout.splitlines()[0] if ffmpeg else None
        enc = subprocess.run([ffmpeg, '-hide_banner', '-encoders'], capture_output=True, text=True, timeout=10, check=True).stdout if ffmpeg else ''
        probe = subprocess.run([ffprobe, '-version'], capture_output=True, text=True, timeout=10, check=True).stdout.splitlines()[0] if ffprobe else None
        available = bool(version and 'libx264' in enc and probe)
        return {'available': available, 'ffmpeg': version, 'ffprobe': probe, 'encoder': 'libx264' if 'libx264' in enc else None, 'fps': [24,25,30,60], 'maxSide': 4096, 'maxPixels': 16777216}
    except (OSError, subprocess.SubprocessError, IndexError):
        return {'available': False, 'ffmpeg': None, 'ffprobe': None, 'encoder': None}


def cleanup(job):
    job['cancel'].set()
    probe = job.get('probe_proc')
    if probe and probe.poll() is None:
        probe.kill()
        try: probe.wait(timeout=10)
        except subprocess.TimeoutExpired: pass
    proc = job.get('proc')
    if proc and proc.poll() is None:
        proc.kill()
        try: proc.wait(timeout=10)
        except subprocess.TimeoutExpired: pass
    if proc and proc.stdin:
        try: proc.stdin.close()
        except (OSError, ValueError): pass
    shutil.rmtree(job['dir'], ignore_errors=True)


def expire():
    while True:
        time.sleep(30)
        with jobs_lock:
            old = [key for key, job in jobs.items() if time.monotonic() - job['touched'] > TTL]
            removed = [jobs.pop(key) for key in old]
        for job in removed: cleanup(job)


threading.Thread(target=expire, daemon=True).start()
atexit.register(lambda: [cleanup(job) for job in list(jobs.values())])


def lookup(key):
    with jobs_lock:
        job = jobs.get(key)
        if not job: raise HTTPException(404, 'Trabajo inexistente o caducado.')
        job['touched'] = time.monotonic()
        return job


def check_origin(request):
    origin=request.headers.get('origin')
    if origin:
        candidate=urlsplit(origin); actual=request.url
        if candidate.scheme != actual.scheme or candidate.netloc.lower() != actual.netloc.lower():
            raise HTTPException(403,'Origen no autorizado.')


@router.get('/capabilities')
def get_capabilities(): return capabilities()


@router.post('/jobs')
async def create(request: Request):
    check_origin(request)
    if request.headers.get('content-type','').split(';')[0].strip().lower()!='application/json': raise HTTPException(415,'Se requiere JSON.')
    payload=bytearray()
    async for chunk in request.stream():
        payload.extend(chunk)
        if len(payload)>4096: raise HTTPException(413,'Configuración demasiado grande.')
    try:
        import json
        body=json.loads(payload)
    except (ValueError,UnicodeDecodeError): raise HTTPException(422,'JSON no válido.')
    if not isinstance(body, dict) or set(body) != {'width','height','fps','frames','crf'}:
        raise HTTPException(422, 'Configuración no válida.')
    w,h,fps,n,crf = (body[k] for k in ('width','height','fps','frames','crf'))
    if any(type(x) is not int for x in (w,h,fps,n,crf)) or min(w,h)<2 or max(w,h)>4096 or w*h>16777216 or w%2 or h%2 or fps not in (24,25,30,60) or not 1<=n<=216000 or not 0<=crf<=51:
        raise HTTPException(422, 'Dimensiones, FPS, fotogramas o calidad no válidos.')
    if not await run_in_threadpool(lambda: capabilities()['available']): raise HTTPException(503, 'FFmpeg, ffprobe o libx264 no están disponibles.')
    with jobs_lock:
        if jobs: raise HTTPException(409, 'Ya existe una exportación activa o pendiente de descarga.')
        directory = tempfile.mkdtemp(prefix='trazostudio-video-')
        if shutil.disk_usage(directory).free < MIN_FREE:
            shutil.rmtree(directory, ignore_errors=True); raise HTTPException(507, 'No hay espacio libre suficiente.')
        key = uuid.uuid4().hex; output = str(Path(directory) / 'complete.mp4')
        args = [binary('ffmpeg'),'-hide_banner','-loglevel','error','-f','image2pipe','-framerate',str(fps),'-vcodec','png','-i','pipe:0','-an','-c:v','libx264','-preset','medium','-crf',str(crf),'-pix_fmt','yuv420p','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,setparams=range=limited:color_primaries=bt709:color_trc=iec61966-2-1:colorspace=bt709','-color_primaries','bt709','-color_trc','iec61966-2-1','-colorspace','bt709','-color_range','tv','-movflags','+faststart','-y',output]
        try: proc = subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,bufsize=0,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        except OSError as exc:
            shutil.rmtree(directory,ignore_errors=True); raise HTTPException(503, 'No se pudo iniciar FFmpeg.') from exc
        jobs[key] = {'dir':directory,'output':output,'proc':proc,'width':w,'height':h,'fps':fps,'frames':n,'index':0,'status':'rendering','lock':threading.Lock(),'ingress':threading.Lock(),'cancel':threading.Event(),'touched':time.monotonic()}
    return {'jobId':key,'frames':n}


def append_frame(job,index,data):
    with job['lock']:
        if job['cancel'].is_set() or job['status']!='rendering': raise HTTPException(409,'Trabajo no disponible.')
        if index != job['index'] or index >= job['frames']: raise HTTPException(409,'Índice de fotograma fuera de orden.')
        try:
            with Image.open(io.BytesIO(data)) as im:
                if im.format!='PNG' or im.size!=(job['width'],job['height']): raise ValueError('Dimensiones o formato incorrectos.')
                im.verify()
        except (ValueError, OSError, UnidentifiedImageError, Image.DecompressionBombError) as exc: raise HTTPException(422,'Fotograma PNG no válido o de tamaño incorrecto.') from exc
        if shutil.disk_usage(job['dir']).free < MIN_FREE or (os.path.exists(job['output']) and os.path.getsize(job['output']) > MAX_OUTPUT): raise HTTPException(507,'Límite de almacenamiento alcanzado.')
        try:
            view=memoryview(data)
            while view:
                written=job['proc'].stdin.write(view)
                if not written: raise BrokenPipeError()
                view=view[written:]
        except (OSError, ValueError) as exc: raise HTTPException(500,'FFmpeg interrumpió la codificación.') from exc
        job['index']+=1;job['touched']=time.monotonic()
        return {'accepted':job['index'],'frames':job['frames']}


@router.put('/jobs/{key}/frames/{index}')
async def frame(key: str,index: int,request: Request):
    check_origin(request);job=lookup(key)
    if not job['ingress'].acquire(blocking=False): raise HTTPException(409,'Hay otro fotograma en curso.')
    try:
        data=bytearray()
        async for chunk in request.stream():
            data.extend(chunk)
            if len(data)>MAX_BYTES: raise HTTPException(413,'Fotograma demasiado grande.')
        return await run_in_threadpool(append_frame,job,index,data)
    except ClientDisconnect:
        with jobs_lock: jobs.pop(key,None)
        await run_in_threadpool(cleanup,job)
        raise
    finally: job['ingress'].release()


def finish_job(job):
    with job['lock']:
        if job['status']!='rendering' or job['index']!=job['frames']: raise HTTPException(409,'Faltan fotogramas.')
        job['status']='finalizing'; job['proc'].stdin.close()
        try: code=job['proc'].wait(timeout=300)
        except subprocess.TimeoutExpired: job['proc'].kill(); job['proc'].wait(); raise HTTPException(500,'FFmpeg no finalizó a tiempo.')
        if job['cancel'].is_set() or code!=0 or not os.path.isfile(job['output']) or not os.path.getsize(job['output']): raise HTTPException(500,'FFmpeg no produjo un MP4 válido.')
        try:
            probe=subprocess.Popen([binary('ffprobe'),'-v','error','-select_streams','v:0','-count_frames','-show_entries','stream=codec_name,width,height,avg_frame_rate,nb_read_frames:format=duration','-of','json',job['output']],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            job['probe_proc']=probe
            if job['cancel'].is_set(): probe.kill()
            try: output,_=probe.communicate(timeout=60)
            except subprocess.TimeoutExpired:
                probe.kill();probe.communicate();raise
            finally: job['probe_proc']=None
            if probe.returncode!=0 or job['cancel'].is_set(): raise ValueError('ffprobe interrumpido')
            import json
            metadata=json.loads(output); stream=metadata['streams'][0]
            if stream['codec_name']!='h264' or int(stream['width'])!=job['width'] or int(stream['height'])!=job['height'] or int(stream['nb_read_frames'])!=job['frames'] or Fraction(stream['avg_frame_rate'])!=job['fps'] or abs(float(metadata['format']['duration'])-job['frames']/job['fps'])>0.001: raise ValueError('Metadatos no coinciden')
        except (OSError,subprocess.SubprocessError,ValueError,ZeroDivisionError,KeyError,IndexError) as exc: raise HTTPException(500,'No se pudo verificar el MP4 terminado.') from exc
        job['metadata']=metadata;job['status']='completed';job['touched']=time.monotonic()
        return {'status':'completed','metadata':metadata,'bytes':os.path.getsize(job['output'])}


@router.post('/jobs/{key}/finish')
async def finish(key: str,request: Request):
    check_origin(request);return await run_in_threadpool(finish_job,lookup(key))


@router.get('/jobs/{key}')
def status(key: str):
    job=lookup(key);return {'status':job['status'],'accepted':job['index'],'frames':job['frames'],'metadata':job.get('metadata')}


@router.delete('/jobs/{key}')
def cancel(key: str,request: Request):
    check_origin(request)
    with jobs_lock: job=jobs.pop(key,None)
    if job: cleanup(job)
    return {'status':'cancelled'}


@router.get('/jobs/{key}/result')
def result(key: str):
    job=lookup(key)
    if job['status']!='completed': raise HTTPException(409,'El vídeo aún no ha terminado.')
    def remove():
        with jobs_lock: jobs.pop(key,None)
        cleanup(job)
    return FileResponse(job['output'],media_type='video/mp4',filename='animacion.mp4',background=BackgroundTask(remove))
