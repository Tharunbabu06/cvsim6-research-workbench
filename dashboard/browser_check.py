"""Small actual-browser verification; three demonstration ODE calls, one 16-start fit."""
import json,time
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT=Path('baseline_outputs/dashboard_verification');OUT.mkdir(exist_ok=True)
def main():
    result={'checks':[],'page_errors':[],'jobs':[]}
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='msedge',headless=True)
        page=browser.new_page(viewport={'width':1440,'height':1000})
        page.on('pageerror',lambda e:result['page_errors'].append(str(e)))
        page.goto('http://127.0.0.1:8765');page.locator('#studyResults article').first.wait_for(state='attached')
        page.screenshot(path=str(OUT/'desktop_overview.png'),full_page=True)
        for name in ['explorer','estimation','research','evidence','overview']:
            page.locator(f'nav [data-page="{name}"]').click();assert page.locator('#'+name).is_visible()
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),name
        result['checks'].append('Five desktop pages render without body overflow')
        page.locator('nav [data-page="research"]').click();assert '45.6%' in page.locator('#research').inner_text();page.screenshot(path=str(OUT/'desktop_research.png'),full_page=True)
        page.locator('nav [data-page="explorer"]').click();page.locator('#search').fill('systolic compliance');assert page.locator('#parameterTable tbody tr').count()==2;page.locator('#search').fill('')
        def start(button):
            with page.expect_response(lambda r:r.url.endswith('/api/jobs') and r.request.method=='POST') as response:page.locator(button).click()
            value=response.value.json();assert 'id' in value,value;result['jobs'].append(value['id']);return value['id']
        def wait(jid):
            deadline=time.monotonic()+100
            while time.monotonic()<deadline:
                state=page.request.get('http://127.0.0.1:8765/api/jobs/'+jid).json()
                if state['status']!='running':assert state['status']=='completed',state;return state['result']
                time.sleep(.25)
            raise AssertionError('Job timed out')
        ode=wait(start('#runODE'));assert len(ode['pressure'])==6 and len(ode['flow'])==6;assert len(ode['pressure'][0])==len(ode['time'])
        page.locator('#odeResult svg').first.wait_for(timeout=10000);result['checks'].append('Explicit original ODE produces six actual pressure/volume/flow trajectories')
        page.locator('#parameterTable [data-param="0"]').fill('73');page.locator('#parameterTable [data-param="0"]').dispatch_event('change');assert page.locator('#odeResult').inner_text()==''
        page.locator('#reset').click();page.locator('nav [data-page="estimation"]').click();page.locator('#mode').select_option('synthetic');page.locator('#combo').select_option('lvef')
        example=wait(start('#generate'));assert 'parameters' not in example and 'evaluation_after_fitting' not in example;assert 'reference_parameters' not in page.locator('#estimation').inner_text()
        page.wait_for_function("document.querySelector('#syntheticNote').textContent.includes('ready')")
        fitted=wait(start('#fit'));assert fitted['known_assumption_count']==20 and len(fitted['fit']['endpoints'])==16;assert 'evaluation_after_fitting' in fitted
        page.locator('#fitResult details').first.wait_for();page.screenshot(path=str(OUT/'desktop_estimation.png'),full_page=True)
        download=page.request.get('http://127.0.0.1:8765/api/jobs/'+result['jobs'][-1]+'/download/outputs.csv');assert download.status==200
        private=page.request.get('http://127.0.0.1:8765/api/jobs/'+result['jobs'][-2]+'/download/private_reference.json');assert private.status==404
        result['checks'].append('Synthetic truth hidden before fitting; 16-start fit and ODE reconstruction complete; public CSV and blocked private download verified')
        # Queue then cancel before inference starts. Only a dashboard child is terminated.
        page.locator('#mode').select_option('manual');jid=start('#fit');page.locator('#cancel').click()
        page.wait_for_function("document.querySelector('#notice').textContent.includes('cancelled')")
        assert page.request.get('http://127.0.0.1:8765/api/jobs/'+jid).json()['status']=='cancelled'
        result['checks'].append('Cancellation and stale-input result clearing verified')
        mobile=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
        mobile.on('pageerror',lambda e:result['page_errors'].append(str(e)))
        mobile.goto('http://127.0.0.1:8765');mobile.locator('#studyResults article').first.wait_for(state='attached')
        for name in ['overview','explorer','estimation','research','evidence']:
            mobile.locator(f'nav [data-page="{name}"]').click();assert mobile.evaluate('document.documentElement.scrollWidth <= innerWidth'),name
        mobile.screenshot(path=str(OUT/'mobile_evidence.png'),full_page=True);result['checks'].append('All five pages checked at 390px with no body overflow')
        assert not result['page_errors'],result['page_errors'];browser.close()
    (OUT/'browser_results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
