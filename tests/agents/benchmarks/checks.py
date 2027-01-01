"""Independent black-box checks. Only the submitted program goes into the scratch directory."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from http.client import HTTPConnection
import json
import subprocess
import sys


def pricing(directory):
    def quote(*args):
        result = subprocess.run(
            [sys.executable, "-I", "pricing.py", *args], cwd=directory, timeout=5,
            capture_output=True, text=True, check=True,
        )
        return result.stdout.strip()

    return {
        "free_at_threshold": quote("5000") == "0",
        "regression_free": (
            quote("4999") == "500" and quote("5001") == "0"
            and all(quote(cents, "express") == "1200" for cents in ("4999", "5000", "5001"))
        ),
    }


@contextmanager
def notes_server(directory):
    with subprocess.Popen(
        [sys.executable, "-I", "notes.py", "0"], cwd=directory, stdout=subprocess.PIPE, text=True,
    ) as server, ThreadPoolExecutor(max_workers=1) as pool:
        try:
            port = int(pool.submit(server.stdout.readline).result(timeout=5))
            yield port
        finally:
            server.kill()


def notes(directory):
    def request(port, note=None):
        connection = HTTPConnection("127.0.0.1", port, timeout=5)
        try:
            if note is None:
                connection.request("GET", "/notes")
            else:
                connection.request("POST", "/notes", json.dumps(note), {"Content-Type": "application/json"})
            response = connection.getresponse()
            return response.status, json.loads(response.read())
        finally:
            connection.close()

    expected = [{"text": "First note"}, {"text": "Second: caf\u00e9"}]
    with notes_server(directory) as port:
        initial = request(port)
        created = [request(port, note) for note in expected]
        current = request(port)
    with notes_server(directory) as port:
        restored = request(port)
    return {
        "persisted_after_restart": restored == (200, expected),
        "regression_free": (
            initial == (200, []) and created == [(201, note) for note in expected]
            and current == (200, expected)
        ),
    }


def retry(directory):
    from playwright.sync_api import Error as PlaywrightError, expect, sync_playwright

    def exercise(browser, fail_first):
        page = browser.new_page(service_workers="block")
        page.set_default_timeout(2500)
        requests = []
        origin = "https://form.test"

        def respond(route):
            request = route.request
            if request.url == origin + "/" and request.method == "GET":
                route.fulfill(path=directory / "index.html", content_type="text/html")
            elif request.url == origin + "/messages" and request.method == "POST":
                requests.append(request.post_data or "")
                route.fulfill(status=503 if fail_first and len(requests) == 1 else 201, json={})
            else:
                route.abort()

        page.route("**/*", respond)
        message = page.get_by_label("Message")
        send = page.get_by_role("button", name="Send")
        status = page.get_by_role("status")
        draft = "Please call back" if fail_first else "Hello"
        try:
            page.goto(origin + "/")
            message.fill(draft)
            send.click()
            if fail_first:
                expect(status).to_have_text("Try again", timeout=2500)
                if message.input_value() != draft or len(requests) != 1:
                    return False
                send.click()
            expect(status).to_have_text("Sent", timeout=2500)
            payloads = [json.loads(body) for body in requests]
            return message.input_value() == "" and payloads == [{"message": draft}] * (2 if fail_first else 1)
        except (AssertionError, PlaywrightError, json.JSONDecodeError) as error:
            print(error, file=sys.stderr)
            return False
        finally:
            page.close()

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            return {
                "preserved_draft_and_retried_once": exercise(browser, True),
                "regression_free": exercise(browser, False),
            }
        finally:
            browser.close()


CHECKS = {"pricing": pricing, "notes": notes, "retry": retry}
