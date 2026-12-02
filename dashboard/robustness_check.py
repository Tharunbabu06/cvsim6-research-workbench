"""Final UI-only check; never submits calculation jobs."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
def main():
    out=Path('baseline_outputs/dashboard_robustness_integration/browser');out.mkdir(parents=True,exist_ok=True);errors=[];posts=[]
    with sync_playwright() as p:
        b=p.chromium.launch(channel='msedge',headless=True)
        for width,height in [(1440,1000),(390,844)]:
            page=b.new_page(viewport={'width':width,'height':height});page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:posts.append(r.url) if r.method=='POST' else None)
            page.goto('http://127.0.0.1:8765');page.locator('#studyResults article').first.wait_for(state='attached')
            for name in ['overview','explorer','estimation','research','evidence']:
                page.locator(f'nav [data-page="{name}"]').click();assert page.locator('#'+name).is_visible();assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            page.locator('#figures img').evaluate_all("imgs=>imgs.forEach(i=>i.loading='eager')");page.wait_for_load_state('networkidle')
            page.screenshot(path=str(out/f'final_evidence_{width}.png'),full_page=True)
            page.locator('nav [data-page="research"]').click();assert '45.6%' in page.locator('#research').inner_text();rob=page.locator('#robustnessStudy');assert rob.is_visible();assert '19' in rob.inner_text();assert '99%' in rob.inner_text();assert '146.971' in rob.inner_text();assert rob.locator('table').count()==3;assert '0.00372715' in rob.inner_text();assert '0.126646' in rob.inner_text();page.screenshot(path=str(out/f'robustness_{width}.png'),full_page=True)
            page.locator('nav [data-page="explorer"]').click();page.locator('#parameterTable [data-param="0"]').fill('73');page.locator('#search').click();assert page.locator('#parameterTable [data-param="0"]').input_value()=='73'
            page.locator('nav [data-page="estimation"]').click();page.locator('#mode').select_option('synthetic');assert not page.locator('[data-obs="1"]').is_editable();page.locator('#mode').select_option('manual');assert page.locator('[data-obs="1"]').is_editable();page.locator('#fitResult').evaluate("e=>e.textContent='stale sentinel'");page.locator('#seed').fill('17');page.locator('#combo').focus();assert page.locator('#fitResult').inner_text()=='';page.locator('nav [data-page="overview"]').click();page.screenshot(path=str(out/f'final_overview_{width}.png'),full_page=True)
            page.close()
        b.close()
    assert not errors,errors;assert not posts,posts
    result={'viewports':[1440,390],'pages_per_viewport':5,'page_errors':errors,'automatic_calculation_requests':posts,'result':'passed'}
    (out/'layout_results.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
if __name__=='__main__':main()
