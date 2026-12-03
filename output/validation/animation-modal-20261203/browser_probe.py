from pathlib import Path
import json
from playwright.sync_api import sync_playwright
out=Path(__file__).resolve().parent
root=out.parents[2]
with sync_playwright() as p:
    b=p.chromium.launch(headless=True);page=b.new_page(viewport={'width':1800,'height':1150});errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:8765')
    page.locator('#file-input').set_input_files(str(root/'outputs/dragon-avanzado/dragon-plano-celshading.png'))
    page.wait_for_function('state.width===1774 && state.file');page.locator('#ink-mode').select_option('magenta')
    page.locator('[data-editor-mode="color"]').click();page.locator('#color-fill-under-ink').check()
    page.locator('#generate').click();page.wait_for_function('state.result && !document.querySelector("#processing-dialog").open',timeout=120000)
    page.locator('[data-editor-mode="color"]').click()
    snapshot='''() => ({canvas:document.querySelector('#editor-stroke-canvas').innerHTML,
      view:document.querySelector('.tab.active').dataset.view,mode:document.body.dataset.editorMode,zoom:state.zoom,
      layers:state.enabled,revision:state.revision,dirty:state.dirty,svg:StudioEditor.svg()})'''
    before=page.evaluate(snapshot)
    page.evaluate('''() => {
      animationDuration=1000;window.playerSamples=[];
      const sample=t=>{const d=document.querySelector('#editor-animation-player');
        if(d.open){const paths=[...d.querySelectorAll('.player-stage svg path')];playerSamples.push({t,opacity:Number(d.querySelector('.player-color').style.opacity),handVisible:!d.querySelector('.player-hand').hidden,
          finished:paths.length>0&&paths.every(p=>p.style.visibility==='visible'&&Number(p.style.strokeDashoffset)===0)});}
        if(!playerSamples.some(s=>s.opacity===1)) requestAnimationFrame(sample);
      };requestAnimationFrame(sample);
    }''')
    page.locator('#editor-play').click();page.wait_for_function("document.querySelector('#editor-animation-player').open")
    page.wait_for_function("document.querySelector('#editor-animation-player .player-color').style.opacity==='1'")
    page.screenshot(path=str(out/'modal-completed.png'))
    samples=page.evaluate('playerSamples')
    assert all(s['finished'] for s in samples if s['opacity']>0),'Color appeared before last stroke'
    assert any(s['handVisible'] for s in samples if not s['finished'])
    assert all(not s['handVisible'] for s in samples if s['finished'])
    start=next(s['t'] for s in samples if s['finished'])
    finish=next(s['t'] for s in samples if s['opacity']==1)
    assert 450<=finish-start<=600,(start,finish)
    assert page.evaluate(snapshot)==before,'Playback mutated main canvas/state'
    desktop=page.locator('#editor-animation-player').bounding_box()
    assert desktop['width']>=1200 and desktop['height']>=800
    page.locator('.player-restart').click();page.wait_for_function("Number(document.querySelector('.player-color').style.opacity)===0")
    page.keyboard.press('Escape');assert not page.locator('#editor-animation-player').is_visible()
    assert page.evaluate(snapshot)==before
    assert page.locator('#editor-play').evaluate('(e)=>document.activeElement===e')
    # Verify all speed choices and actual completion time with one-second base.
    page.locator('#editor-play').click();page.wait_for_function("!document.querySelector('.player-play').disabled")
    speed_times={}
    for speed in [1,2,3,5]:
        page.locator(f'[data-player-speed="{speed}"]').click()
        page.locator('.player-duration').fill('1');page.locator('.player-duration').press('Tab')
        start_time=page.evaluate('performance.now()');page.locator('.player-restart').click()
        page.wait_for_function("document.querySelector('.player-color').style.opacity==='1'")
        measured=page.evaluate('performance.now()')-start_time
        expected=1000/speed+500
        assert expected-60<=measured<=expected+400,(speed,measured)
        speed_times[str(speed)]=measured
    # Color has its own editable duration and never enters the drawing counter.
    page.locator('.player-color-duration').fill('1.2');page.locator('.player-color-duration').press('Tab')
    page.locator('.player-restart').click()
    page.wait_for_function("Number(document.querySelector('.player-color').style.opacity)>.1 && Number(document.querySelector('.player-color').style.opacity)<.9")
    assert page.locator('.player-clock').inner_text()=='1 / 1 s'
    page.wait_for_function("document.querySelector('.player-color').style.opacity==='1'")
    page.locator('.player-color-duration').fill('0.5');page.locator('.player-color-duration').press('Tab')
    page.locator('.player-duration').fill('20');page.locator('.player-duration').press('Tab')
    page.locator('[data-player-speed="2"]').click()
    assert 'Trazado: 10 s' in page.locator('.player-total').inner_text()
    page.locator('.player-duration').fill('2.5');page.locator('.player-duration').press('Tab')
    assert page.locator('.player-duration').input_value()=='20'
    page.locator('#animation-player-title').click()
    page.screenshot(path=str(out/'modal-completed.png'))
    page.evaluate("document.documentElement.dataset.theme='dark'")
    page.screenshot(path=str(out/'modal-dark.png'))
    page.evaluate("document.documentElement.dataset.theme='light'")
    page.locator('[data-player-speed="1"]').click()
    page.keyboard.press('Escape')
    # Native duration is restored; seek opens the modal rather than the main animation view.
    page.evaluate('animationDuration=20000')
    page.locator('#editor-seek').fill('400');page.locator('#editor-seek').dispatch_event('input')
    page.wait_for_function("document.querySelector('#editor-animation-player').open && !document.querySelector('.player-play').disabled")
    assert page.locator('.player-play').inner_text()=='Reproducir'
    page.locator('.player-show-hand').uncheck();assert page.locator('.player-hand').is_hidden()
    page.locator('.player-show-hand').check();assert page.locator('.player-hand').is_visible()
    page.locator('.player-hand-size').fill('140');page.locator('.player-hand-size').dispatch_event('input')
    assert page.locator('.player-hand-value').inner_text()=='140%'
    after=page.evaluate(snapshot)
    assert after==before,{k:{'before':str(before[k])[:200],'after':str(after[k])[:200]} for k in before if before[k]!=after[k]}
    page.keyboard.press('Escape')
    page.set_viewport_size({'width':390,'height':844});page.locator('#editor-play').click()
    page.wait_for_function("document.querySelector('#editor-animation-player').open && !document.querySelector('.player-play').disabled")
    page.locator('.player-duration').fill('1');page.locator('.player-duration').press('Tab')
    page.locator('[data-player-speed="5"]').click()
    page.wait_for_function("document.querySelector('.player-color').style.opacity==='1'")
    page.locator('#animation-player-title').click()
    mobile=page.locator('#editor-animation-player').bounding_box();stage=page.locator('.player-stage').bounding_box()
    page.screenshot(path=str(out/'modal-mobile.png'))
    assert mobile['width']<=390 and mobile['height']<=844 and stage['height']>300,{'modal':mobile,'stage':stage}
    page.keyboard.press('Escape')
    assert not errors,errors
    result={'fade_ms_observed':finish-start,'speed_completion_ms':speed_times,'separate_color_duration':True,'integer_drawing_seconds':True,'hand_preserved':True,'samples':samples,'editor_unchanged':True,'restart_and_escape':True,
      'focus_restored':True,'seek_isolated':True,'desktop':desktop,'mobile':mobile,'page_errors':errors}
    (out/'browser-results.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k!='samples'},indent=2));b.close()
