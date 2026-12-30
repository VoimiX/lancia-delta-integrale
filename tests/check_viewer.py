"""Exercise the offline viewer in desktop Chromium and an emulated touch viewport."""
import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

import os
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
folder = root / ('build' if '--rebuilt' in sys.argv else 'model')
viewer = folder / 'Delta-Integrale-Martini.html'
reports = root / 'build' / 'tests'
reports.mkdir(exist_ok=True, parents=True)


def check(browser, phone):
    width, height = (390, 844) if phone else (1080, 720)
    mode = 'phone' if phone else 'desktop'
    page = browser.new_page(viewport={'width': width, 'height': height}, offline=True,
                            is_mobile=phone, has_touch=phone, reduced_motion='reduce')
    page.set_default_timeout(90000)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda m: errors.append(m.text[:300]) if m.type == 'error' else None)
    page.goto(viewer.as_uri() + '#mirror')
    page.locator('#status').wait_for(state='detached')
    assert not errors, errors
    assert page.locator('html').get_attribute('lang') == 'en'
    assert page.locator('canvas').get_attribute('aria-label').startswith('Interactive 3D')
    assert page.locator('#views button').all_inner_texts() == [
        'Overview', 'Side', 'Rear', 'Top', 'Headlights', 'Grille', 'Cockpit', 'Taillights']
    assert page.locator('#panels button').count() == 5
    assert page.locator('header').is_hidden()
    assert page.locator('#detail option').all_inner_texts() == [
        'Details', 'Dashboard', 'Center console', 'Left mirror', 'Right mirror', 'Mirror housing',
        'Rearview mirror', 'Mirror bracket', 'Windshield', 'A-pillar', 'Front fender', 'Paint and side sill']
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
                               ('right-mirror', False), ('windshield', False), ('mirror', True)]:
        page.goto(viewer.as_uri() + '#' + fragment)
        page.locator('#detail.selected').wait_for()
        spin.wait_for(state='hidden' if interior else 'visible')
        assert page.locator('header').is_hidden()
    page.goto(viewer.as_uri())
    page.locator('header').wait_for()
    state()
    assert not errors, errors
    page.close()


with sync_playwright() as pw:
    args = ['--use-angle=d3d11', '--ignore-gpu-blocklist'] if sys.platform == 'win32' else []
    browser = pw.chromium.launch(headless=True, executable_path=os.getenv('CHROMIUM_PATH'), args=args)
    for phone in (False, True):
        check(browser, phone)
    browser.close()
    print('Offline viewer checks passed.')
