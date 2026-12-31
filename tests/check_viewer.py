"""Exercise the offline or hosted viewer in desktop Chromium and an emulated touch viewport."""
import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

import argparse
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
source = parser.add_mutually_exclusive_group()
source.add_argument('--rebuilt', action='store_true')
source.add_argument('--url', help='Hosted viewer URL, e.g. http://127.0.0.1:8000/')
options = parser.parse_args()
root = Path(__file__).resolve().parents[1]
folder = root / ('build' if options.rebuilt else 'model')
viewer = options.url or (folder / 'Delta-Integrale-Martini.html').as_uri()
reports = root / 'build' / ('tests-online' if options.url else 'tests')
reports.mkdir(exist_ok=True, parents=True)


def check(browser, phone):
    width, height = (390, 844) if phone else (1080, 720)
    mode = 'phone' if phone else 'desktop'
    page = browser.new_page(viewport={'width': width, 'height': height}, offline=not options.url,
                            is_mobile=phone, has_touch=phone, reduced_motion='reduce')
    page.set_default_timeout(90000)
    errors = []
    page.on('download', lambda d: errors.append('Unexpected download: ' + d.suggested_filename))
    if options.url and phone:
        # Exercise the uncompressed fallback on the second run.
        page.add_init_script('delete window.DecompressionStream')
    responses = []
    page.on('response', lambda r: responses.append(r.url.split('?')[0]))
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda m: errors.append(m.text[:300]) if m.type == 'error' else None)
    page.goto(viewer + '#mirror')
    page.locator('#status').wait_for(state='detached')
    assert not errors, errors
    if options.url:
        suffix = '.glb' if phone else '.glb.gz'
        assert len([r for r in responses if r.endswith(suffix)]) == 1, responses
    assert page.locator('html').get_attribute('lang') == 'en'
    assert page.locator('canvas').get_attribute('aria-label').startswith('Interactive 3D')
    assert page.locator('#views button').all_inner_texts() == [
        'Overview', 'Side', 'Rear', 'Top', 'Headlights', 'Grille', 'Cockpit', 'Taillights']
    assert page.locator('#panels button').count() == 5
    assert page.locator('header').is_hidden()
    assert page.locator('#detail option').all_inner_texts() == [
        'Details', 'Dashboard', 'Center console', 'Left mirror', 'Right mirror', 'Mirror housing',
        'Rearview mirror', 'Mirror bracket', 'Windshield', 'A-pillar', 'Front fender',
        'Bumper inlets', 'Rear quarter', 'Paint and side sill']
    assert page.locator('nav #Spin').count() == 0
    spin = page.locator('#Spin')
    hazards = page.locator('#Hazards')

    def hit(x, y):
        if phone:
            page.touchscreen.tap(x, y)
        else:
            page.mouse.click(x, y)

    def press(target):
        if phone:
            target.tap()
        else:
            target.click()

    def control(name):
        press(page.get_by_role('button', name=name, exact=True))

    def pose(name):
        page.select_option('#detail', label=name)
        assert page.locator('#detail.selected').count() == 1

    def state(*ids):
        active = page.locator('#panels [aria-pressed=true]').evaluate_all('bs => bs.map(b => b.id)')
        assert set(active) == set(ids), (mode, ids, active)
        assert not errors, errors

    def settled():
        page.locator('canvas[aria-busy=false]').wait_for()

    def snapshot(name):
        page.screenshot(path=reports / f'{mode}-{name}.png', animations='disabled')
        print(mode, name, flush=True)
        assert not errors, errors

    assert spin.is_hidden()
    snapshot('mirror')
    pose('Mirror bracket')
    assert spin.is_hidden()
    snapshot('bracket')
    pose('Mirror housing')
    assert spin.is_visible()
    snapshot('housing')
    hit(width / 2, height / 2)
    settled()
    state('Door_L')
    snapshot('housing-open')
    control('Left door')
    settled()
    state()
    pose('Windshield')
    snapshot('windshield')
    pose('Front fender')
    snapshot('fender')
    control('Hood')
    settled()
    state('Bonnet')
    snapshot('fender-open')
    control('Hood')
    settled()
    state()
    pose('Bumper inlets')
    snapshot('bumper')
    # The round metal fitting must not toggle the lights.
    hit(*((193, 369) if phone else (535, 301)))
    state()
    hit(*((313, 372) if phone else (791, 315)))
    state('Hazards')
    page.locator('#Hazards.lit').wait_for()
    pose('Rear quarter')
    state('Hazards')
    hit(*((56, 433) if phone else (244, 434)))
    state()
    snapshot('quarter')
    state()
    for side, door in [('Left', 'Door_L'), ('Right', 'Door_R')]:
        pose(side + ' mirror')
        assert spin.is_visible()
        snapshot(side.lower() + '-mirror')
        # Mirror glass and fairings ride on the corresponding door.
        hit(width / 2, height / 2)
        settled()
        state(door)
        snapshot(side.lower() + '-mirror-open')
        control(side + ' door')
        settled()
        state()
    for title in ['A-pillar', 'Paint and side sill']:
        pose(title)
        assert spin.is_visible()
    control('Cockpit')
    assert spin.is_hidden()
    pose('Dashboard')
    assert spin.is_hidden()
    pose('Center console')
    assert spin.is_hidden()
    snapshot('console')
    hit(*((194, 344) if phone else (538, 286)))
    state('Hazards')
    assert hazards.get_attribute('title') == 'Turn off the hazard lights'
    page.locator('#Hazards.lit').wait_for()
    page.locator('#Hazards:not(.lit)').wait_for()
    page.locator('#Hazards.lit').wait_for()
    control('Taillights')
    hit(*((343, 416) if phone else (962, 345)))
    state()
    assert hazards.get_attribute('title') == 'Turn on the hazard lights'
    control('Grille')
    snapshot('grille')
    control('Headlights')
    snapshot('lamps')
    hit(*((320, 551) if phone else (789, 538)))
    state('Hazards')
    page.locator('#Hazards.lit').wait_for()
    snapshot('indicators')
    control('Hazards')
    state()
    hit(*((275, 421) if phone else (683, 255)))
    state('Lights')
    snapshot('lights-on')
    # The inner main beam lens controls the same lighting circuit.
    hit(*((158, 412) if phone else (482, 243)))
    state()
    hit(*((158, 412) if phone else (482, 243)))
    state('Lights')
    assert page.locator('#Lights').get_attribute('title') == 'Turn off the headlights'
    control('Hazards')
    state('Lights', 'Hazards')
    control('Lights')
    state('Hazards')
    control('Hazards')
    state()
    for title in ['Rear', 'Top', 'Side', 'Overview']:
        control(title)
    snapshot('overview')
    for title in ['Left door', 'Hood', 'Right door']:
        control(title)
    settled()
    state('Door_L', 'Bonnet', 'Door_R')
    snapshot('open')
    for title in ['Left door', 'Hood', 'Right door']:
        control(title)
    settled()
    state()
    control('Start')
    assert spin.inner_text() == 'Stop' and spin.get_attribute('aria-pressed') == 'true'
    assert spin.get_attribute('title') == 'Stop rotating the car'
    control('Stop')
    assert spin.inner_text() == 'Start' and spin.get_attribute('aria-pressed') == 'false'
    control('Start')
    control('Cockpit')
    assert spin.is_hidden() and spin.inner_text() == 'Start'
    control('Overview')
    assert spin.is_visible()
    assert page.locator('header').is_visible()
    # Direct inspection links must also work in an already open tab.
    for fragment, interior in [('bracket', True), ('housing', False), ('left-mirror', False),
                               ('right-mirror', False), ('windshield', False), ('bumper', False),
                               ('quarter', False), ('handbrake', True), ('mirror', True)]:
        page.goto(viewer + '#' + fragment)
        page.locator('#detail.selected').wait_for()
        spin.wait_for(state='hidden' if interior else 'visible')
        assert page.locator('header').is_hidden()
        if fragment == 'handbrake':
            snapshot('handbrake')
            state()
    # Each link opens its own door once. The inner panel must remain pickable
    # past the cage. Resizing after a click or tap must leave the door closed.
    for fragment, door, desktop_hit, touch_hit in [
            ('cage', 'Door_L', (122, 380), (45, 378)),
            ('cage-right', 'Door_R', (968, 401), (345, 368))]:
        page.goto(viewer + '#' + fragment)
        page.locator(f'#{door}[aria-pressed=true]').wait_for()
        state(door)
        snapshot(fragment)
        hit(*(touch_hit if phone else desktop_hit))
        settled()
        state()
        page.set_viewport_size({'width': width, 'height': height - 24})
        state()
        page.set_viewport_size({'width': width, 'height': height})
        state()
    page.goto(viewer + '#')
    page.locator('#status').wait_for(state='detached')
    page.locator('header').wait_for()
    assert spin.is_enabled()
    state()
    assert not errors, errors
    page.close()


def check_retry(browser):
    page = browser.new_page()
    page.set_default_timeout(90000)
    # A truncated response must offer a retry instead of leaving a blank canvas.
    page.route('**/*.glb*', lambda route: route.fulfill(status=200, body=b'glTF'), times=1)
    page.goto(viewer)
    retry = page.get_by_role('button', name='Try again')
    retry.wait_for()
    assert page.locator('nav').is_hidden()
    retry.click()
    page.locator('#status').wait_for(state='detached')
    page.locator('#Spin').wait_for()
    assert page.locator('#Spin').is_enabled()
    page.close()
    print('Hosted retry passed.')


with sync_playwright() as pw:
    args = ['--use-angle=d3d11', '--ignore-gpu-blocklist'] if sys.platform == 'win32' else []
    browser = pw.chromium.launch(headless=True, executable_path=os.getenv('CHROMIUM_PATH'), args=args)
    for phone in (False, True):
        check(browser, phone)
    if options.url:
        check_retry(browser)
    browser.close()
    print('Hosted viewer checks passed.' if options.url else 'Offline viewer checks passed.')
