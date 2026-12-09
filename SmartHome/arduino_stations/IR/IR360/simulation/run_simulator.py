#!/usr/bin/env python3
"""Open a local-source Wokwi draft in a dedicated browser; never save/publish it."""
import json,os,shutil,subprocess,tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parent
CLI=['npx','--yes','--package','@playwright/cli@0.1.22','playwright-cli','-s=ir360']

def run(*args):
    completed=subprocess.run(CLI+list(args),cwd=ROOT,capture_output=True,text=True)
    with (ROOT/'evidence/launcher.log').open('a') as log:log.write(completed.stdout+completed.stderr)
    if completed.returncode or '### Error' in completed.stdout:
        raise RuntimeError('Browser step failed. See simulation/evidence/launcher.log')
    return completed.stdout

def main():
    if not shutil.which('npx'):
        candidates=list((Path.home()/'.nvm/versions/node').glob('*/bin/npx'))
        if candidates:
            selected=max(candidates,key=lambda p:tuple(int(x) for x in p.parent.parent.name.lstrip('v').split('.')))
            os.environ['PATH']=str(selected.parent)+os.pathsep+os.environ.get('PATH','')
        else:raise SystemExit('Node.js/npm with npx is required to open this simulator.')
    (ROOT/'evidence').mkdir(exist_ok=True)
    print('Opening IR360 in a dedicated Wokwi browser...',flush=True)
    run('open','https://wokwi.com/projects/new/esp32-c3','--headed')
    run('resize','1700','1050')
    run('snapshot')
    payload={n:(ROOT/n).read_text() for n in ['sketch.ino','diagram.json','libraries.txt']}
    script=r'''async (page) => {
      const files=PAYLOAD;
      await page.waitForFunction(()=>window.monaco?.editor?.getModels().some(m=>m.uri.toString()==='vfs:sketch.ino'));
      await page.getByRole('button',{name:'diagram.json',exact:true}).click();
      await page.evaluate(files=>{for(const name of ['sketch.ino','diagram.json']){
        const model=window.monaco.editor.getModels().find(m=>m.uri.toString()==='vfs:'+name);
        if(!model)throw new Error('Missing editor model: '+name);model.setValue(files[name]);
      }},files);
      await page.getByRole('button',{name:'Library Manager',exact:true}).click();
      await page.getByRole('button',{name:'Add a new library',exact:true}).click();
      await page.getByRole('textbox').fill('IRremote');
      await page.getByRole('menuitem',{name:'IRremote',exact:true}).click();
      await page.getByRole('button',{name:'libraries.txt',exact:true}).click();
      await page.evaluate(text=>window.monaco.editor.getModels().find(m=>m.uri.toString()==='vfs:libraries.txt').setValue(text),files['libraries.txt']);
      await page.getByRole('button',{name:'sketch.ino',exact:true}).click();
      await page.getByRole('button',{name:'Zoom, grid, and more',exact:true}).click();
      await page.getByRole('menuitem',{name:'Fit F',exact:true}).click();
      await page.keyboard.press('Escape');
      await page.getByRole('button',{name:'Start the simulation',exact:true}).click();
      let running=false;
      try {
        await page.getByRole('button',{name:'Stop the simulation',exact:true}).waitFor({timeout:45000});
        await page.mouse.click(1650,180);await page.keyboard.press('f');running=true;
      } catch (_) { /* The free compiler queue may take longer; leave the draft open. */ }
      return {loaded:true,cloudSaved:false,simulation:running?'running':'compiling; check browser'};
    }'''.replace('PAYLOAD',json.dumps(payload))
    with tempfile.NamedTemporaryFile(mode='w',suffix='.js',delete=False) as f:f.write(script);file=Path(f.name)
    try:run('run-code','--filename',str(file))
    finally:file.unlink(missing_ok=True)
    print('Simulator opened. Wait for IR360 SIM READY in the serial monitor. No public project was saved.',flush=True)

if __name__=='__main__':main()
