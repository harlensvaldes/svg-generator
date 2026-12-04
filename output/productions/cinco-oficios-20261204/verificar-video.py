"""Read-only export validation: full decode and complete browser playback.

This verifies file function, not continuous multimodal artistic perception.
"""
import json
import subprocess
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent
video = OUT / 'video-completo.mp4'
started = time.monotonic()
probe = subprocess.run(['ffprobe', '-v', 'error', '-count_frames',
    '-show_streams', '-show_format', '-of', 'json', str(video)],
    capture_output=True, text=True, check=True)
metadata = json.loads(probe.stdout)
(OUT / 'video-ffprobe.json').write_text(probe.stdout, encoding='utf-8')
decode = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(video),
    '-fps_mode', 'passthrough', '-enc_time_base', 'demux',
    '-f', 'null', '-'], capture_output=True, text=True)
assert decode.returncode == 0, decode.stderr
with sync_playwright() as pw:
    browser = pw.chromium.connect_over_cdp('http://127.0.0.1:9334')
    page = browser.contexts[0].new_page()
    page.goto(video.as_uri())
    page.wait_for_selector('video')
    page.wait_for_function('document.querySelector("video").readyState>=2')
    page.evaluate('''async()=>{
      const v=document.querySelector('video');v.pause();v.currentTime=0;
      v.muted=true;v.loop=false;window.playbackFrames=[];
      function record(now,m){playbackFrames.push({mediaTime:m.mediaTime,
        presentedFrames:m.presentedFrames,wallMs:now});
        if(!v.ended)v.requestVideoFrameCallback(record);}
      v.requestVideoFrameCallback(record);await v.play();
    }''')
    page.wait_for_function('document.querySelector("video").ended', timeout=40000)
    playback = page.evaluate('''()=>{const v=document.querySelector('video');
      const q=v.getVideoPlaybackQuality();return {ended:v.ended,
        currentTime:v.currentTime,duration:v.duration,width:v.videoWidth,
        height:v.videoHeight,error:v.error?.message||null,
        totalVideoFrames:q.totalVideoFrames,droppedVideoFrames:q.droppedVideoFrames,
        frames:playbackFrames};}''')
    (OUT / 'video-browser-playback.json').write_text(json.dumps(playback), encoding='utf-8')
    page.close()
stream = next(s for s in metadata['streams'] if s['codec_type']=='video')
duration = float(stream.get('duration',metadata['format']['duration']))
summary = dict(file=video.name, bytes=video.stat().st_size,
    width=stream['width'], height=stream['height'], durationSeconds=duration,
    countedFrames=int(stream['nb_read_frames']),
    effectiveFps=int(stream['nb_read_frames'])/duration,
    averageFps=stream['avg_frame_rate'], nominalFps=stream['r_frame_rate'],
    fullDecodeExitCode=decode.returncode, decodeErrors=decode.stderr,
    browserEnded=playback['ended'], browserErrors=playback['error'],
    browserDroppedFrames=playback['droppedVideoFrames'],
    observedFrameCallbacks=len(playback['frames']),
    validationSeconds=time.monotonic()-started,
    artisticContinuousVideoPerception='NOT AVAILABLE; no PASS inferred from playback or stills')
(OUT / 'video-validation.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2),flush=True)
