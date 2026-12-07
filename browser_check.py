"""Exercise the offline report on desktop and mobile."""
from pathlib import Path
import base64
import json
from playwright.sync_api import sync_playwright

root = Path("results").resolve()
data = json.loads((root/"report_metrics.json").read_text())
with sync_playwright() as p:
    browser = p.chromium.launch()
    for name,w,h in [("desktop",1366,900),("mobile",390,844)]:
        page = browser.new_page(viewport={"width":w,"height":h})
        size = 4 if name == "mobile" else 10
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.route("http**/*",lambda route:route.abort())
        page.goto((root/"report.html").as_uri())
        assert page.locator("#comparison circle").count() == len(data["comparisons"])
        assert page.locator("#headline").inner_text() == f'0 / {len(data["comparisons"])}'
        assert page.locator("#headline-text").inner_text() == f'Pairs with lift above 1 in 2015 (0 of {len(data["comparisons"])} in 2014).'
        assert "2014 lift" in page.locator("#comparison desc").text_content()
        page.get_by_role("link", name="Browse product rules").click()
        assert page.evaluate("location.hash") == "#ledger"
        for year in ("2014","2015","combined"):
            page.locator(f'[data-period="{year}"]').click()
            expected = data["periods"][year]["rules"]
            assert page.locator("#rules tr").count() == min(size, len(expected))
        page.locator("#next").click()
        assert page.locator("#page-range").inner_text().startswith(str(size + 1) + "–")
        page.locator("#prev").click()
        assert page.locator("#page-range").inner_text().startswith("1–")
        page.locator("#search").fill("milk")
        expected = [r for r in expected if "milk" in r["antecedent"].lower() or "milk" in r["consequent"].lower()]
        assert page.locator("#rules tr").count() == min(size, len(expected))
        page.locator("#search").fill("zzzz-no-product")
        assert page.get_by_text("No rules match these filters.").is_visible()
        page.locator("#search").fill("")
        page.locator('[data-period="2015"]').click()
        page.locator("#min-lift").select_option("1")
        expected = [r for r in data["periods"]["2015"]["rules"] if r["lift"] >= 1]
        assert page.locator("#rules tr").count() == min(size, len(expected))
        page.locator("#sort").select_option("joint_count")
        values = [int(x.replace(",","")) for x in page.locator("#rules tr td:nth-child(3)").all_text_contents()]
        assert values == sorted((r["joint_count"] for r in expected), reverse=True)[:size]
        page.locator("#min-lift").select_option("0")
        page.locator("#sort").select_option("lift")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
        assert page.locator(".table-wrap").evaluate("(el) => el.scrollWidth <= el.clientWidth+1")
        if name == "mobile":
            assert page.locator("#rules td[data-label=Lift]").first.is_visible()
            assert page.locator("#rules td[data-label=Confidence]").first.is_visible()
        assert not errors, errors
        shot = page.screenshot(full_page=True,type="jpeg",quality=85)
        (root/f"report_{name}.jpg").write_bytes(shot)
        encoded = base64.b64encode(shot).decode()
        for k in range(0,len(encoded),6000):
            print(f"BASKET_SHOT_{name}_{k//6000} "+encoded[k:k+6000],flush=True)
        page.close()
    browser.close()
print("BASKET_BROWSER_PASS")
