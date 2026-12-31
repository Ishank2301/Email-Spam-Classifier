"""Browser regression. Run against a prepared localhost release or the deployed URL."""
from playwright.sync_api import sync_playwright
import sys

url = sys.argv[1].rstrip("/")
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="chrome", headless=True)
    page = b.new_page(viewport={"width": 390, "height": 850})
    requests = []
    page.on("request", lambda r: requests.append(r.post_data_json) if r.url.endswith("/api/predict") else None)
    assert page.goto(url, timeout=60000).status == 200
    result = page.locator('#result')
    run_button = page.locator('#run')
    message = page.locator('#message')
    message.fill("home later")
    run_button.click()
    page.wait_for_function("document.querySelector('#result').textContent.includes('spam score')")
    message.fill("?!")
    assert not result.inner_text()
    run_button.click()
    page.wait_for_function("document.querySelector('#result').textContent.includes('No safety assessment')")
    page.locator('#clear').click()
    assert not result.inner_text()
    page.wait_for_timeout(200)
    assert not result.inner_text()
    b.close()
