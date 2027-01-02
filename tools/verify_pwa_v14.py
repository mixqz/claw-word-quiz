"""Real-browser offline PWA smoke test, isolated synthetic profile and HTTP server.

python3 -m pip install playwright
python3 -m playwright install chromium
python3 tools/verify_pwa_v14.py [--chromium /path/to/chromium]
"""
import argparse
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading
from playwright.sync_api import sync_playwright

APP = Path(__file__).resolve().parent.parent
PREFIX = '/claw-word-quiz/'
CACHE = 'mallang-word-quiz-v24'

class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass
    def do_GET(self):
        if self.path.split('?', 1)[0] == PREFIX + 'sw.js' and getattr(self.server, 'worker_override', None):
            data = self.server.worker_override
            self.send_response(200)
            self.send_header('Content-Type', 'application/javascript')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if self.path.startswith(PREFIX):
            self.path = '/' + self.path[len(PREFIX):]
            return super().do_GET()
        self.send_error(404)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--chromium', default=None)
    args = parser.parse_args()
    server = ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Handler, directory=str(APP)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = 'http://127.0.0.1:%d%s' % (server.server_port, PREFIX)
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(
                executable_path=args.chromium, headless=True,
                args=['--no-sandbox', '--disable-dev-shm-usage', '--no-proxy-server',
                      '--autoplay-policy=no-user-gesture-required'])
            ctx = browser.new_context(viewport={'width': 390, 'height': 720},
                                      has_touch=True, is_mobile=True)
            page = ctx.new_page()
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.goto(url, wait_until='load')
            page.evaluate("""async () => {
                const other = await caches.open('unrelated-test-app');
                await other.put('/other-app/index.html', new Response('other app'));
                await navigator.serviceWorker.ready;
            }""")
            page.reload(wait_until='load')
            page.wait_for_function('!!navigator.serviceWorker.controller')
            info = page.evaluate("""async () => ({
                names: await caches.keys(),
                count: (await (await caches.open('%s')).keys()).length
            })""" % CACHE)
            assert CACHE in info['names'] and 'unrelated-test-app' in info['names'], info
            assert info['count'] == 199, info
            print('PASS real-browser install, scope, precache:', info['count'], 'assets')
            # Explicitly turn off all network in an isolated context (no production data).
            ctx.set_offline(True)
            page.reload(wait_until='load')
            assert page.title() == '말랑 낱말 퀴즈'
            assert page.locator('#edu-start').is_visible()
            page.locator('#edu-free-open').click()
            page.locator('#continue-cta').wait_for(state='visible')
            assert page.locator('#continue-cta').is_visible()
            print('PASS offline reload and child learning home')
            result = page.evaluate("""async () => {
                const r = await fetch('en-sprite-e0.mp3', {headers: {Range: 'bytes=5-14'}});
                return {status:r.status, range:r.headers.get('Content-Range'),
                        bytes:Array.from(new Uint8Array(await r.arrayBuffer()))};
            }""")
            ref = (APP / 'en-sprite-e0.mp3').read_bytes()
            assert result == {'status':206, 'range':f'bytes 5-14/{len(ref)}',
                              'bytes':list(ref[5:15])}, result
            print('PASS real-browser offline audio range, byte-for-byte')
            page.locator('#continue-cta').click()
            page.locator('#screen-play:not([hidden])').wait_for()
            assert page.locator('#screen-play').is_visible()
            print('PASS offline quiz starts normally')
            assert not errors, errors
            # Publish a harmless test revision to the isolated HTTP server while the
            # quiz is open. It must wait for the existing client to close.
            ctx.set_offline(False)
            next_cache = 'mallang-word-quiz-v999'
            server.worker_override = (APP / 'sw.js').read_bytes().replace(CACHE.encode(), next_cache.encode())
            page.evaluate('async () => (await navigator.serviceWorker.getRegistration()).update()')
            page.wait_for_function('async () => !!(await navigator.serviceWorker.getRegistration()).waiting', timeout=30000)
            assert page.locator('#screen-play').is_visible()
            assert CACHE in page.evaluate('async () => caches.keys()')
            print('PASS update waits during an active quiz')
            page.close()
            page = ctx.new_page()
            page.goto(url, wait_until='load')
            page.wait_for_function("async () => { const names = await caches.keys(); return names.includes('mallang-word-quiz-v999') && !names.includes('mallang-word-quiz-v24'); }", timeout=30000)
            assert 'unrelated-test-app' in page.evaluate('async () => caches.keys()')
            print('PASS next client activates update and preserves unrelated cache')
            ctx.close()
            browser.close()
            print('PASS no JavaScript page errors')
    finally:
        server.shutdown()
        server.server_close()

if __name__ == '__main__':
    main()
