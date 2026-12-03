from __future__ import annotations

import base64
import json
import sys
import time
from pathlib import Path

import requests
import websocket

PORT = 9333
FRONTEND = 'http://127.0.0.1:5173'
WIDTH = 1600
HEIGHT = 900


def connect_page():
    pages = requests.get(f'http://127.0.0.1:{PORT}/json/list', timeout=10).json()
    page = next((item for item in pages if item.get('type') == 'page'), None)
    if not page:
        raise RuntimeError('No Chrome page target available')
    socket = websocket.create_connection(
        page['webSocketDebuggerUrl'],
        timeout=30,
        http_proxy_host=None,
        http_proxy_port=None,
        suppress_origin=True,
    )
    return socket


class Chrome:
    def __init__(self, socket):
        self.socket = socket
        self.sequence = 0

    def command(self, method, params=None):
        self.sequence += 1
        message_id = self.sequence
        self.socket.send(json.dumps({'id': message_id, 'method': method, 'params': params or {}}))
        while True:
            message = json.loads(self.socket.recv())
            if message.get('id') == message_id:
                if 'error' in message:
                    raise RuntimeError(f'{method}: {message["error"]}')
                return message.get('result', {})

    def evaluate(self, expression):
        result = self.command('Runtime.evaluate', {
            'expression': expression,
            'awaitPromise': True,
            'returnByValue': True,
        })
        return result.get('result', {}).get('value')

    def wait_for(self, expression, timeout=30):
        deadline = time.time() + timeout
        while time.time() < deadline:
            if self.evaluate(expression):
                return
            time.sleep(0.2)
        raise TimeoutError(expression)

    def navigate(self, path):
        self.command('Page.navigate', {'url': FRONTEND + path})
        self.wait_for("document.readyState === 'complete'")
        time.sleep(1.0)

    def type_into(self, selector, text):
        self.evaluate(f"document.querySelector({json.dumps(selector)})?.focus()")
        self.command('Input.insertText', {'text': text})
        time.sleep(0.25)

    def click(self, selector):
        self.evaluate(f"document.querySelector({json.dumps(selector)})?.click()")
        time.sleep(0.25)

    def screenshot(self, path):
        result = self.command('Page.captureScreenshot', {
            'format': 'png',
            'captureBeyondViewport': False,
            'fromSurface': True,
        })
        Path(path).write_bytes(base64.b64decode(result['data']))


def main(output_dir):
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    chrome = Chrome(connect_page())
    chrome.command('Page.enable')
    chrome.command('Runtime.enable')
    chrome.command('Emulation.setDeviceMetricsOverride', {
        'width': WIDTH,
        'height': HEIGHT,
        'deviceScaleFactor': 1,
        'mobile': False,
    })

    chrome.navigate('/')
    chrome.wait_for("!!document.querySelector('#home-title')", timeout=30)
    time.sleep(2)
    chrome.screenshot(output / 'home.png')

    chrome.type_into('input[aria-label="AI app or model name"]', 'Genie AI Chatbot')
    chrome.screenshot(output / 'home-typed.png')
    chrome.click('.search-button')
    chrome.wait_for("location.pathname === '/verdict' && !!document.querySelector('.verdict-hero')", timeout=30)
    time.sleep(1)
    chrome.screenshot(output / 'verdict.png')

    chrome.navigate('/compare')
    chrome.wait_for("!!document.querySelector('input[aria-label=\"Tool 1 name\"]')")
    chrome.type_into('input[aria-label="Tool 1 name"]', 'ChatGPT')
    chrome.type_into('input[aria-label="Tool 2 name"]', 'Claude')
    chrome.click('.compare-form-card button[type="submit"]')
    chrome.wait_for("!!document.querySelector('.compare-results-grid')", timeout=30)
    time.sleep(0.8)
    chrome.screenshot(output / 'compare.png')

    chrome.socket.close()
    print(json.dumps({
        'captures': [str(path) for path in sorted(output.glob('*.png'))],
        'viewport': [WIDTH, HEIGHT],
    }, indent=2))


if __name__ == '__main__':
    main(sys.argv[1])
