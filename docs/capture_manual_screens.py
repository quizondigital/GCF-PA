"""Capture Finance Staff screenshots for the user manual."""
import base64
import json
import subprocess
import time
import urllib.request
from pathlib import Path

from websocket import create_connection

ROOT = Path(__file__).resolve().parent
IMAGES = ROOT / "manual_images"
IMAGES.mkdir(parents=True, exist_ok=True)
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PORT = 9223
BASE = "http://127.0.0.1:5055"
PROFILE = Path("/tmp/gcf-manual-chrome")


class CDP:
    def __init__(self, url):
        self.ws = create_connection(url, timeout=30)
        self.msg_id = 0

    def call(self, method, **params):
        self.msg_id += 1
        payload = {"id": self.msg_id, "method": method, "params": params}
        self.ws.send(json.dumps(payload))
        while True:
            raw = json.loads(self.ws.recv())
            if raw.get("id") == self.msg_id:
                if "error" in raw:
                    raise RuntimeError(f"{method}: {raw['error']}")
                return raw.get("result", {})

    def evaluate(self, expression):
        result = self.call(
            "Runtime.evaluate",
            expression=expression,
            awaitPromise=True,
            returnByValue=True,
        )
        if result.get("exceptionDetails"):
            raise RuntimeError(result["exceptionDetails"])
        return result.get("result", {}).get("value")

    def screenshot(self, name, full_page=True):
        metrics = self.call("Page.getLayoutMetrics")
        content = metrics.get("cssContentSize") or metrics.get("contentSize")
        width = 1280
        height = 900
        if full_page and content:
            height = max(900, int(content.get("height", 900)))
            width = max(1280, int(content.get("width", 1280)))
        self.call(
            "Emulation.setDeviceMetricsOverride",
            width=width,
            height=min(height, 2200),
            deviceScaleFactor=1,
            mobile=False,
        )
        time.sleep(0.3)
        data = self.call("Page.captureScreenshot", format="png", fromSurface=True)
        path = IMAGES / name
        path.write_bytes(base64.b64decode(data["data"]))
        print(f"saved {path.name} {width}x{min(height, 2200)}")
        return path

    def navigate(self, url):
        self.call("Page.navigate", url=url)
        self.wait_ready()

    def wait_ready(self, timeout=15):
        deadline = time.time() + timeout
        while time.time() < deadline:
            state = self.evaluate("document.readyState")
            if state == "complete":
                time.sleep(0.4)
                return
            time.sleep(0.2)
        raise TimeoutError("page did not finish loading")


def wait_debugger():
    deadline = time.time() + 20
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json/list", timeout=1) as resp:
                tabs = json.loads(resp.read().decode())
            pages = [tab for tab in tabs if tab.get("type") == "page" and tab.get("webSocketDebuggerUrl")]
            if pages:
                return pages[0]["webSocketDebuggerUrl"]
        except Exception:
            time.sleep(0.3)
    raise RuntimeError("Chrome debugger did not start")


def main():
    PROFILE.mkdir(parents=True, exist_ok=True)
    chrome = subprocess.Popen(
        [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--no-first-run",
            "--no-default-browser-check",
            f"--remote-debugging-port={PORT}",
            "--window-size=1280,900",
            f"--user-data-dir={PROFILE}",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        ws_url = wait_debugger()
        cdp = CDP(ws_url)
        cdp.call("Page.enable")
        cdp.call("Runtime.enable")
        cdp.call(
            "Emulation.setDeviceMetricsOverride",
            width=1280,
            height=900,
            deviceScaleFactor=1,
            mobile=False,
        )

        cdp.navigate(f"{BASE}/login")
        cdp.screenshot("01_login.png", full_page=False)

        cdp.evaluate(
            """
            (() => {
              document.querySelector('input[name="email"]').value = 'finance@example.org';
              document.querySelector('input[name="password"]').value = 'FinanceStaff1!';
              document.querySelector('form').submit();
              return true;
            })()
            """
        )
        time.sleep(1.2)
        cdp.wait_ready()
        cdp.screenshot("02_overview.png", full_page=False)

        cdp.navigate(f"{BASE}/people")
        cdp.screenshot("03_people.png", full_page=True)

        cdp.navigate(f"{BASE}/people/new")
        cdp.screenshot("04_add_person.png", full_page=True)

        cdp.navigate(f"{BASE}/people/import")
        cdp.screenshot("05_people_import.png", full_page=True)

        cdp.navigate(f"{BASE}/contributions")
        cdp.screenshot("06_contributions.png", full_page=True)

        cdp.navigate(f"{BASE}/contributions/new")
        cdp.evaluate(
            """
            (() => {
              const search = document.getElementById('person_search');
              if (search) {
                search.value = 'Ada';
                search.dispatchEvent(new Event('input', { bubbles: true }));
              }
              const total = document.getElementById('gift-total');
              if (total) {
                total.value = '75.00';
                total.dispatchEvent(new Event('input', { bubbles: true }));
              }
              const fundAmount = document.querySelector('.fund-amount');
              if (fundAmount) {
                fundAmount.value = '75.00';
                fundAmount.dispatchEvent(new Event('input', { bubbles: true }));
              }
              return true;
            })()
            """
        )
        time.sleep(0.8)
        cdp.screenshot("07_record_contribution.png", full_page=True)

        cdp.navigate(f"{BASE}/contributions/import")
        cdp.screenshot("08_contributions_import.png", full_page=True)

        cdp.navigate(f"{BASE}/reports?year_id=1")
        cdp.screenshot("09_reports.png", full_page=True)

        cdp.evaluate(
            """
            (() => {
              const link = document.querySelector('.statement-pdf');
              if (link) link.click();
              return !!link;
            })()
            """
        )
        time.sleep(0.8)
        cdp.screenshot("10_combine_letter.png", full_page=False)

        cdp.navigate(f"{BASE}/help")
        cdp.screenshot("11_help.png", full_page=True)
    finally:
        chrome.terminate()
        try:
            chrome.wait(timeout=5)
        except Exception:
            chrome.kill()


if __name__ == "__main__":
    main()
