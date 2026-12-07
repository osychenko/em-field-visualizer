"""Optional real Chromium smoke test; run with app.py on localhost:8050."""
import os
from playwright.sync_api import sync_playwright, expect


def main():
    url=os.environ.get("DASHBOARD_URL","http://127.0.0.1:8050")
    with sync_playwright() as playwright:
        browser=playwright.chromium.launch(args=[
            "--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"])
        page=browser.new_page(viewport={"width":1440,"height":1000})
        page.goto(url,wait_until="domcontentloaded")
        page.get_by_text("Global environment · 3D",exact=True).click()
        globe=page.frame_locator("#globe-viewport")
        globe.locator("#canvas-host canvas").wait_for(state="visible",timeout=30000)
        globe.locator("#status").wait_for(state="hidden",timeout=30000)
        globe.locator("#borders").check()
        globe.locator("#lower-air").check()
        globe.locator("#magnetic").check()
        globe.locator("#axis").check()
        for name in ("overview","north","south","equator"):
            globe.locator(f'[data-camera="{name}"]').click()
        globe.locator("#reset").click()
        page.get_by_text("Physics laboratory",exact=True).click()
        page.locator("#lab-workspace").wait_for(state="visible")
        page.get_by_text("Global environment · 3D",exact=True).click()
        globe.locator("#canvas-host canvas").wait_for(state="visible")
        for layer in ("borders","lower-air","magnetic","axis"):
            assert globe.locator("#"+layer).is_checked(), f"{layer} state was lost"
        page.get_by_text("Animated laboratory · 3D",exact=True).click()
        player=page.frame_locator("#player-viewport")
        player.locator("#canvas-host canvas").wait_for(state="visible",timeout=30000)
        player.locator("#status").wait_for(state="hidden",timeout=30000)
        player.locator("#play").click()
        expect(player.locator("#phase-value")).not_to_have_text("0%")
        player.locator("#pause").click()
        expect(player.locator("#play")).to_be_enabled()
        player.locator("#reset").click()
        expect(player.locator("#phase-value")).to_have_text("0%")
        player.locator("#closed").uncheck()
        player.locator("#scene").select_option("wave")
        expect(player.locator("#model-kind")).to_have_text("Normalized analytical illustration")
        expect(player.locator("#circuit-controls")).to_be_hidden()
        player.locator("#phase").fill("0.5")
        expect(player.locator("#phase-value")).to_have_text("50%")
        player.locator("#speed").select_option("2")
        player.locator("#camera-reset").click()
        page.get_by_text("Global environment · 3D",exact=True).click()
        page.get_by_text("Animated laboratory · 3D",exact=True).click()
        expect(player.locator("#scene")).to_have_value("wave")
        expect(player.locator("#phase-value")).to_have_text("50%")
        page.get_by_text("Scientific experiments",exact=True).first.click()
        page.locator("#science-workspace").wait_for(state="visible")
        page.get_by_text("Animated laboratory · 3D",exact=True).click()
        expect(player.locator("#phase-value")).to_have_text("50%")
        browser.close()
        print("PASS: real WebGL globe and laboratory, playback, scenes and persistent mode state")


if __name__=="__main__":
    main()
