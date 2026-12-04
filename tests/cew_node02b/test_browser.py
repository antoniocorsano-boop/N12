"""Browser verification of the injected controls against original B1.2 SVG DOM contract.
Not a production viewer deployment or proof of source page READY.
"""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from tests.cew_node02b.test_viewer_bridge import GRAPH,PAGE,LEGACY
from experiments.cew_node02b.viewer_bridge import attach_to_existing_viewer

def main():
    html=attach_to_existing_viewer(LEGACY, GRAPH, PAGE)
    results=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True, executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for width in (390,1200):
            page=browser.new_page(viewport={"width":width,"height":700})
            page.set_content(html)
            assert page.locator('#cewNodeSelection').inner_text()=='Pilastro 32 · TAV-02S'
            assert '6,25 m' in page.locator('#cewNodeRelations').inner_text()
            assert '4,95 m' in page.locator('#cewNodeRelations').inner_text()
            # Select actual overlay markers in the original viewer SVG tree.
            page.locator('.cew-node-tick[data-pillar="31"]').evaluate('(node)=>node.dispatchEvent(new MouseEvent("click",{bubbles:true}))')
            assert page.locator('#cewNodeSelection').inner_text()=='Pilastro 31 · TAV-02S'
            assert '6,25 m' in page.locator('#cewNodeRelations').inner_text()
            assert '4,95 m' not in page.locator('#cewNodeRelations').inner_text()
            page.locator('.cew-node-tick[data-pillar="33"]').evaluate('(node)=>node.dispatchEvent(new MouseEvent("click",{bubbles:true}))')
            assert '4,95 m' in page.locator('#cewNodeRelations').inner_text()
            assert '6,25 m' not in page.locator('#cewNodeRelations').inner_text()
            page.locator('.cew-node-tick[data-pillar="32"]').focus()
            page.keyboard.press('Enter')
            assert page.locator('#cewNodeSelection').inner_text()=='Pilastro 32 · TAV-02S'
            assert page.locator('#cewNodeRelations').inner_text().count(' m ')==2
            assert page.locator('svg#drawingSvg > g#pageGroup > g#cewNodeOverlay').count()==1
            assert page.locator('svg#drawingSvg image').get_attribute('href')=='/api/drawing/render/TAV-02S?dpi=90'
            results.append({"viewport_px":width,"node_switch":"31->33->32 PASS","legacy_svg_preserved":True,"page_frame_test":"SYNTHETIC_READY_FIXTURE"})
            page.close()
        browser.close()
    print(json.dumps(results,indent=2))
if __name__=='__main__':main()