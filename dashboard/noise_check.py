"""Saved-page rendering only; intercept and abort any calculation POST."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT=Path('baseline_outputs/dashboard_noise_integration/browser')
def main():
    OUT.mkdir(parents=True,exist_ok=True);errors=[];posts=[];checks=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='msedge',headless=True)
        for width,height in [(1440,1000),(390,844)]:
            page=browser.new_page(viewport=dict(width=width,height=height))
            page.on('pageerror',lambda error:errors.append(str(error)))
            def gate(route):
                request=route.request
                if request.method!='GET':posts.append(dict(method=request.method,url=request.url));route.abort()
                else:route.continue_()
            page.route('**/*',gate)
            page.goto('http://127.0.0.1:8766/#research');section=page.locator('#noiseStudy');section.wait_for(state='visible')
            evidence=page.request.get('http://127.0.0.1:8766/api/evidence').json();data=evidence['studies']['noise']['data']
            text=section.inner_text();assert 'grid-wide persistence not established' in text.lower();assert 'approximate 95% family coverage' in text;assert 'neither equivalence nor reversal' in text
            # Compare each displayed effect and interval to the exact saved evidence via the UI formatter.
            for j,(name,value) in enumerate(data['scenarios'].items()):
                row=section.locator('table').first.locator('tbody tr').nth(j)
                displayed=page.evaluate('v=>[fmt(v.D),v.CI99.map(fmt).join(" to ")]',value)
                assert row.locator('td').nth(1).inner_text()==displayed[0]
                assert row.locator('td').nth(2).inner_text()==displayed[1]
            target_details=section.locator('details').nth(0);target_details.locator('summary').click()
            target_rows=target_details.locator('tbody tr');assert target_rows.count()==10
            for j,(_,value) in enumerate(data['scenarios'].items()):
                for a,arm in enumerate(['LVEF','CO']):
                    row=target_rows.nth(j*2+a)
                    expected=page.evaluate('v=>v.map(fmt)',value['arms'][arm]['MAE'])
                    assert row.locator('td').all_inner_texts()[2:]==expected
            section.locator('details').nth(1).locator('summary').click();section.locator('img').evaluate_all("imgs=>imgs.forEach(i=>i.loading='eager')")
            page.wait_for_load_state('networkidle');assert section.locator('img').count()==5
            assert section.locator('img').evaluate_all('imgs=>imgs.every(i=>i.complete&&i.naturalWidth>0)')
            page.screenshot(path=str(OUT/f'noise_{width}.png'),full_page=True)
            for name in ['overview','explorer','estimation','research','evidence']:
                page.locator(f'nav [data-page="{name}"]').click();assert page.locator('#'+name).is_visible();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            page.locator('#figures img').evaluate_all("imgs=>imgs.forEach(i=>i.loading='eager')");page.wait_for_load_state('networkidle')
            assert page.locator('#figures img').count()==16
            page.wait_for_function("[...document.querySelectorAll('#figures img')].every(i=>i.complete&&i.naturalWidth>0)")
            # Preserve existing editing/mode/stale-result behavior without requesting calculations.
            page.locator('nav [data-page="estimation"]').click();page.locator('#mode').select_option('manual');assert page.locator('[data-obs="1"]').is_editable()
            page.locator('#mode').select_option('synthetic');assert not page.locator('[data-obs="1"]').is_editable()
            page.locator('#fitResult').evaluate("e=>e.textContent='stale sentinel'");page.locator('#seed').fill('17');page.locator('#combo').focus();assert page.locator('#fitResult').inner_text()==''
            checks.append(dict(width=width,noise_rows=5,target_rows=10,figures=16,automatic_requests=0));page.close()
        browser.close()
    assert not errors,errors;assert not posts,posts
    result=dict(result='passed',viewports=checks,page_errors=errors,non_GET_requests=posts,calculations_executed=0)
    (OUT/'results.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
