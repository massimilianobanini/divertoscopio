"""Synthetic public regressions; no live ChatGPT, claims, or proprietary fixtures."""
from pathlib import Path
import os
import sys
import json
from copy import deepcopy
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'modules/pee_v04d'))
from pee import SceneCombat
from pee.player_html import render
from pee.fog_renderer import draw


def scene_view(kind='square'):
    scene = SceneCombat(kind=kind, size=1.5, unit='m')
    for x in range(3):
        for y in range(3):
            scene.apply(f'cell-{x}-{y}', 'cell_set', authorized=True, at=[x,y,0], height_m=0)
    scene.apply('actor', 'actor_set', authorized=True, id='A', label='Esploratore', at=[1,1,0], height_m=0)
    scene.apply('obs', 'observe_precise', authorized=True, id='A')
    view = scene.query('view', observer='A')
    assert scene.snapshot() == SceneCombat.restore(scene.snapshot()).snapshot()
    private = SceneCombat.restore(scene.snapshot())
    private.apply('secret', 'actor_set', authorized=True, id='B', label='SECRET_SYNTHETIC', at=[2,2,0], height_m=8, grounded=False, modes=['fly'], secret=True)
    private.apply('obs2', 'observe_precise', authorized=True, id='A')
    assert private.query('view', observer='A') == view
    before = deepcopy(view)
    ET.fromstring(draw(view, {}))
    html = render(view, {})
    assert view == before and 'SECRET_SYNTHETIC' not in html
    return view


def browser_checks(view):
    from playwright.sync_api import sync_playwright
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    js = (ROOT / 'landing.js').read_text(encoding='utf-8')
    with sync_playwright() as pw:
        opts = {'executable_path': os.environ['CHROMIUM_PATH']} if os.environ.get('CHROMIUM_PATH') else {}
        browser = pw.chromium.launch(**opts)
        for width in (320,390,768,1280):
            page = browser.new_page(viewport={'width':width,'height':844})
            page.route('**/*', lambda route: route.abort())
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.set_content(render(view, {}))
            page.locator('#tool').select_option('measure')
            for cell in ('0,0,0','0,1,0'):
                page.locator(f'section:not([hidden]) [data-cell="{cell}"]').first.click(force=True)
            assert '1,5 m' in page.locator('#measurement').inner_text()
            for mode in ('spell','move','ping','inspect'):
                page.locator('#tool').select_option(mode)
                assert 'Seleziona due punti' in page.locator('#measurement').inner_text()
                assert page.locator('#map .selected-cell').count() == 0
                assert page.locator('#draft').input_value() == ''
            page.set_content(html, wait_until='domcontentloaded')
            page.add_script_tag(content=js)
            buttons = page.locator('[data-start-divertoscopio]')
            for i in range(buttons.count()):
                buttons.nth(i).click()
                assert page.locator('#prompt-modal').is_visible()
                assert page.locator('#guarantee-start-notice').count() == 0
                assert page.locator('#prompt-modal a[href$="/ULTRA-GARANZIA.md"]').count() == 0
                assert page.locator('#prompt-modal [aria-describedby="modal-description"]').count() == 1
                assert page.locator('#garanzia a[href$="/ULTRA-GARANZIA.md"]').count() >= 1
                assert page.locator('#faq a[href$="/ULTRA-GARANZIA.md"]').count() >= 1
                assert 'La sola indisponibilità di contenuti protetti' in page.locator('#faq').text_content()
                assert 'un contenuto di terzi che non possiamo' not in page.locator('body').inner_text()
                assert page.locator('#generated-prompt').input_value() == 'https://github.com/massimilianobanini/divertoscopio\n\nIniziamo'
                page.keyboard.press('Escape')
                assert not page.locator('#prompt-modal').is_visible()
            assert not errors, errors
            page.close()
        browser.close()


if __name__ == '__main__':
    for topology in ('square','hex_pointy','hex_flat'):
        scene_view(topology)
    print('PASS: replay, secrecy and read-only rendering on three grid topologies')
    if '--browser' in sys.argv:
        browser_checks(scene_view())
        print('PASS: four viewports, mode reset and all landing start buttons')
