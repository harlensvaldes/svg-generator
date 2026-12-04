"""Run against an explicitly started local server; uses synthetic PNG frames."""
import io, json, os, subprocess, tempfile, urllib.request, urllib.error
from pathlib import Path
from PIL import Image

BASE=os.environ.get('TRAZO_TEST_URL','http://127.0.0.1:8765')+'/api/professional-video'
def req(path,method='GET',data=None,content='application/json'):
    request=urllib.request.Request(BASE+path,data=data,method=method,headers={'Content-Type':content})
    with urllib.request.urlopen(request,timeout=90) as result: return result.read()
def jsonreq(path,method='GET',data=None): return json.loads(req(path,method,None if data is None else json.dumps(data).encode()))
def make():
    b=io.BytesIO();Image.new('RGB',(32,24),(120,80,40)).save(b,format='PNG');return b.getvalue()
assert jsonreq('/capabilities')['available']
try:
    urllib.request.urlopen(urllib.request.Request(BASE+'/jobs',data=b'{}',method='POST',headers={'Content-Type':'application/json','Origin':'https://example.com'}));raise AssertionError('cross origin accepted')
except urllib.error.HTTPError as e: assert e.code==403
try: jsonreq('/jobs','POST',dict(width=33,height=24,fps=30,frames=1,crf=20)); raise AssertionError('odd accepted')
except urllib.error.HTTPError as e: assert e.code==422
png=make()
for fps in (24,25,30,60):
    job=jsonreq('/jobs','POST',dict(width=32,height=24,fps=fps,frames=fps,crf=20))['jobId']
    try:
        try: req(f'/jobs/{job}/frames/0','PUT',b'not png','image/png');raise AssertionError('invalid PNG accepted')
        except urllib.error.HTTPError as e: assert e.code==422
        try: req(f'/jobs/{job}/frames/1','PUT',png,'image/png');raise AssertionError('out of order accepted')
        except urllib.error.HTTPError as e: assert e.code==409
        for i in range(fps): req(f'/jobs/{job}/frames/{i}','PUT',png,'image/png')
        done=jsonreq(f'/jobs/{job}/finish','POST'); stream=done['metadata']['streams'][0]
        assert int(stream['nb_read_frames'])==fps and stream['codec_name']=='h264'
        encoded=req(f'/jobs/{job}/result');assert len(encoded)>0
        if fps==24:
            with tempfile.TemporaryDirectory() as folder:
                path=Path(folder)/'probe.mp4';path.write_bytes(encoded)
                ffmpeg=Path(__file__).resolve().parent.parent/'.work/ffmpeg-local/ffmpeg.exe'
                trace=subprocess.run([str(ffmpeg),'-hide_banner','-loglevel','verbose','-i',str(path),'-c:v','copy','-bsf:v','trace_headers','-frames:v','1','-f','null','-'],capture_output=True,text=True,check=True).stderr
                import re
                codes={key:int(re.search(key+r'\s+[01]+ = (\d+)',trace).group(1)) for key in ('colour_primaries','transfer_characteristics','matrix_coefficients','video_full_range_flag')}
                assert codes=={'colour_primaries':1,'transfer_characteristics':13,'matrix_coefficients':1,'video_full_range_flag':0},codes
    finally: jsonreq(f'/jobs/{job}','DELETE')
job=jsonreq('/jobs','POST',dict(width=32,height=24,fps=30,frames=30,crf=20))['jobId']
jsonreq(f'/jobs/{job}','DELETE')
try: jsonreq(f'/jobs/{job}');raise AssertionError('cancelled job persists')
except urllib.error.HTTPError as e: assert e.code==404
print('PASS: CFR encoding 24/25/30/60, invalid dimensions, order and cancellation')
