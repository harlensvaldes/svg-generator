"""Verify the two finished videos and compare decoded frames to renderer PNGs."""
import json, subprocess, sys
from pathlib import Path
from PIL import Image
import numpy as np

root=Path(__file__).resolve().parent.parent
out=root/'output/validation/TS-PROFESSIONAL-EXPORT-004'
ffmpeg=root/'.work/ffmpeg-local/ffmpeg.exe';ffprobe=root/'.work/ffmpeg-local/ffprobe.exe'
reports={}
for name,width,height,fps in [('fullhd',1920,1080,30),('4k',3840,2160,60)]:
    video=out/(name+'.mp4')
    result=subprocess.run([str(ffprobe),'-v','error','-select_streams','v:0','-count_frames','-show_entries','stream=codec_name,width,height,pix_fmt,avg_frame_rate,r_frame_rate,nb_read_frames,color_space,color_transfer,color_primaries,color_range:format=duration','-of','json',str(video)],capture_output=True,text=True,check=True)
    info=json.loads(result.stdout);stream=info['streams'][0]; count=fps*20
    assert stream['codec_name']=='h264' and stream['width']==width and stream['height']==height and stream['pix_fmt']=='yuv420p'
    assert int(stream['nb_read_frames'])==count and stream['avg_frame_rate']==f'{fps}/1'
    assert abs(float(info['format']['duration'])-20)<.001
    frames=subprocess.run([str(ffprobe),'-v','error','-select_streams','v:0','-show_entries','frame=best_effort_timestamp_time','-of','json',str(video)],capture_output=True,text=True,check=True)
    timestamps=[float(f['best_effort_timestamp_time']) for f in json.loads(frames.stdout)['frames']]
    assert len(timestamps)==count
    max_error=max(abs(t-i/fps) for i,t in enumerate(timestamps));assert max_error<.00001
    decode=subprocess.run([str(ffmpeg),'-v','error','-i',str(video),'-f','null','-'],capture_output=True,text=True)
    assert decode.returncode==0,decode.stderr
    headers=subprocess.run([str(ffmpeg),'-hide_banner','-loglevel','verbose','-i',str(video),'-c:v','copy','-bsf:v','trace_headers','-frames:v','1','-f','null','-'],capture_output=True,text=True,check=True).stderr
    import re
    color_codes={key:int(re.search(key+r'\s+[01]+ = (\d+)',headers).group(1)) for key in ('colour_primaries','transfer_characteristics','matrix_coefficients','video_full_range_flag')}
    assert color_codes=={'colour_primaries':1,'transfer_characteristics':13,'matrix_coefficients':1,'video_full_range_flag':0},color_codes
    comparisons={}
    for label,index in [('initial',0),('middle',10*fps),('fade',int(19.75*fps)),('final',count-1)]:
        target=out/f'{name}-decoded-{label}.png'
        subprocess.run([str(ffmpeg),'-v','error','-i',str(video),'-vf',f'select=eq(n\\,{index})','-vsync','0','-frames:v','1','-y',str(target)],check=True)
        with Image.open(target) as actual,Image.open(out/f'{name}-reference-{label}.png') as reference:
            a=np.asarray(actual.convert('RGB'),dtype=np.int16); b=np.asarray(reference.convert('RGB'),dtype=np.int16)
            diff=np.abs(a-b);comparisons[label]={'frame':index,'meanAbsoluteRgb':float(diff.mean()),'maxAbsoluteRgb':int(diff.max())}
    reports[name]={'probe':info,'h264ColorCodes':color_codes,'frameCount':len(timestamps),'maxPtsErrorSeconds':max_error,'fullDecodeReturnCode':decode.returncode,'comparisons':comparisons}
    print(name,'verified',flush=True)
(out/'verification.json').write_text(json.dumps(reports,indent=2),encoding='utf-8')
