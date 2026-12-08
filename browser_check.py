"""Test the current offline report on its source data and capture each view."""
from pathlib import Path
import base64
import json
from playwright.sync_api import sync_playwright, expect
root=Path("results").resolve()
data=json.loads((root/"report_metrics.json").read_text())
print("SCREENING_SUMMARY "+json.dumps([{k:v for k,v in row.items() if k!="rows"} for row in data["screening"]]),flush=True)
print("SIZE_SUMMARY "+json.dumps(data["composition"]["sizes"]),flush=True)
with sync_playwright() as p:
    browser=p.chromium.launch()
    for device,w,h in [("desktop",1366,900),("mobile",390,844)]:
        page=browser.new_page(viewport={"width":w,"height":h})
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.route("http**/*",lambda route:route.abort())
        page.goto((root/"report.html").as_uri())
        size=4 if device=="mobile" else 10
        assert page.locator("#all-count").inner_text()=="14,963"
        if device=="mobile":
            assert not page.locator("#pair-matrix").is_visible()
            page.locator("#matrix-overview summary").click()
        assert page.locator("#pair-matrix button").count()==90
        page.locator("#pair-matrix button").nth(3).click()
        assert page.locator("#pair-matrix button[aria-pressed=true]").count()==2
        page.locator("#matrix-period").select_option("2014")
        assert page.locator("#pair-detail .pair-year").count()==2
        page.locator("#matrix-period").select_option("combined")
        page.locator("#pair-first").select_option("whole milk")
        page.locator("#pair-second").select_option("yogurt")
        assert page.locator("#pair-title").inner_text()=="whole milk + yogurt"
        if device=="mobile":
            page.locator("#matrix-overview summary").click()
            assert page.locator("#pair-second").is_visible()
        page.locator("#matrix-view .compact-details summary").click()
        page.locator("#matrix-next").click()
        assert not page.locator("#matrix-prev").is_disabled()
        page.locator("#matrix-prev").click()
        page.locator("#matrix-view .compact-details summary").click()
        for view,label in [("matrix-view","Pair matrix"),("basket-view","Basket sizes"),("study-view","Year check"),("ledger","Rule ledger")]:
            page.get_by_role("button",name=label,exact=True).click()
            assert page.locator(".workspace:not([hidden])").count()==1
            if view=="basket-view":
                assert page.locator("#size-chart rect").count()==12
                assert page.locator("#frequency .freq-row").count()==11
            if view=="study-view":
                if device=="mobile":
                    assert not page.locator("#fixed-study .study").is_visible()
                    page.locator("#fixed-study summary").click()
                expect(page.locator("#comparison circle")).to_have_count(9)
                assert page.locator("#headline").inner_text()=="0 / 9"
                assert "0 of 9" in page.locator("#screen-finding").inner_text()
                page.locator("#screen-lift").select_option("1")
                assert "No 2014 pair" in page.locator("#screen-finding").inner_text()
                page.locator("#screen-support").select_option("0.0025")
                page.locator("#screen-lift").select_option("0")
                assert "selected pairs" in page.locator("#screen-finding").inner_text()
                page.locator("#screen-support").select_option("0.005")
                if device=="mobile":
                    page.locator("#fixed-study summary").click()
            if view=="ledger":
                for year in ("2014","2015","combined"):
                    page.locator(f'[data-period="{year}"]').click()
                    assert page.locator("#rules tr").count()==min(size,len(data["periods"][year]["rules"]))
                page.locator("#next").click()
                assert page.locator("#page-range").inner_text().startswith(str(size+1)+"–")
                page.locator("#prev").click()
                page.locator("#search").fill("milk")
                assert page.locator("#rules tr").count()>0
                page.locator("#search").fill("zzzz-no-product")
                assert page.get_by_text("No rules match these filters.").is_visible()
                page.locator("#search").fill("")
                page.locator('[data-period="2015"]').click()
                page.locator("#min-lift").select_option("1")
                page.locator("#sort").select_option("joint_count")
                expected=[r for r in data["periods"]["2015"]["rules"] if r["lift"]>=1]
                values=[int(x.replace(",","")) for x in page.locator("#rules tr td:nth-child(3)").all_text_contents()]
                assert values==sorted((r["joint_count"] for r in expected),reverse=True)[:size]
                page.locator("#min-lift").select_option("0")
                page.locator("#sort").select_option("lift")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
            assert not errors,errors
            page.evaluate("document.activeElement.blur();window.scrollTo(0,0)")
            shot=page.screenshot(full_page=True,type="jpeg",quality=85)
            (root/f"workbench_{device}_{view}.jpg").write_bytes(shot)
            encoded=base64.b64encode(shot).decode()
            for k in range(0,len(encoded),6000):
                print(f"WORKBENCH_SHOT_{device}_{view}_{k//6000} "+encoded[k:k+6000],flush=True)
        page.close()
    browser.close()
print("WORKBENCH_BROWSER_PASS")
