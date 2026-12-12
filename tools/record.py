"""Record the live local API console in Chromium. Run from the repository root."""
import json
import os
import secrets
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import urlopen
from playwright.sync_api import sync_playwright

out=Path('evidence')
out.mkdir(exist_ok=True)
key=secrets.token_urlsafe(24)
base='http://127.0.0.1:8090'
with subprocess.Popen([sys.executable,'app.py','--no-browser'],env={**os.environ,'MANDI_TOKEN':key},
                      stdout=subprocess.DEVNULL) as server:
    try:
        for _ in range(240):
            try:
                with urlopen(base+'/health',timeout=1) as r:
                    if r.status==200:
                        break
            except OSError:
                time.sleep(.5)
        else:
            raise RuntimeError('Collector did not start')
        with sync_playwright() as p:
            browser=p.chromium.launch()
            size={'width':1100,'height':800}
            ctx=browser.new_context(viewport=size,record_video_dir=str(out),record_video_size=size)
            page=ctx.new_page()
            page.goto(base+'/#'+key)
            page.get_by_label('Search words').fill('Basmati')
            page.get_by_label('State',exact=True).fill('Punjab')
            page.get_by_label('Sort by').select_option('price_asc')
            page.wait_for_timeout(2500)
            def click(label):
                with page.expect_response(lambda r:'/v1/lots?' in r.url) as actual:
                    page.get_by_role('button',name=label).click()
                return actual.value
            first=click('Search lots')
            assert first.status==200
            first_ids={row['id'] for row in first.json()['items']}
            page.wait_for_timeout(4500)
            page.screenshot(path=str(out/'api-proof.png'))
            page.mouse.wheel(0,340)
            page.wait_for_timeout(3500)
            page.mouse.wheel(0,-800)
            page.wait_for_timeout(1000)
            second=click('Next page')
            assert first_ids.isdisjoint(row['id'] for row in second.json()['items'])
            page.wait_for_timeout(4500)
            page.get_by_label('Search words').fill('!!')
            assert click('Search lots').status==400
            page.wait_for_timeout(3500)
            page.get_by_label('Search words').fill('Sharbati')
            page.get_by_label('State',exact=True).fill('Madhya Pradesh')
            assert click('Search lots').json()['items']
            page.wait_for_timeout(3500)
            video=page.video
            ctx.close()
            raw=video.path()
            browser.close()
        subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(raw),'-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'mandi-demo.mp4')],check=True)
    finally:
        server.terminate()
