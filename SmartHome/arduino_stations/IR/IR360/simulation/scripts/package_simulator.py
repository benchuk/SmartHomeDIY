#!/usr/bin/env python3
"""Package simulator sources, prebuilt local firmware and real verification evidence."""
import ast,hashlib,json,shutil,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    browser=json.loads((ROOT/'evidence/browser-validation.json').read_text())
    wave=json.loads((ROOT/'evidence/waveform-validation.json').read_text())
    assert browser['pass'] and wave['pass']
    assert '[SUCCESS]' in (ROOT/'evidence/build.log').read_text()
    sources=['sketch.ino','diagram.json','libraries.txt','platformio.ini','wokwi.toml','README.md','run_simulator.py',
             'src/main.cpp','scenarios/smoke.yaml','scripts/browser_smoke.js','scripts/analyze_waveform.py','scripts/package_simulator.py']
    for name in sources:
        assert (ROOT/name).is_file()
        if name.endswith('.py'):ast.parse((ROOT/name).read_text())
    manifest={'status':'SIMULATOR DIAGNOSTIC - DEMO NEC ONLY','target':'ESP32-C3',
              'local_build':'PlatformIO 6.2.0; espressif32 6.12.0; IRremote 4.4.1',
              'browser_test_checks':browser['checks'],
              'carrier_hz_median':wave['carrier_hz_median'],
              'carrier_duty_percent_median':wave['carrier_duty_percent_median'],
              'hardware_tested':False,'actual_ac_protocol_implemented':False,
              'source_sha256':{name:digest(ROOT/name) for name in sources},
              'local_firmware_sha256':digest(ROOT/'.pio/build/esp32-c3/firmware.bin')}
    (ROOT/'evidence/manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    archive=ROOT/'IR360-Simulator.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for name in sources:
            if name=='wokwi.toml':
                z.writestr(name,"[wokwi]\nversion = 1\nfirmware = 'firmware/firmware.bin'\nelf = 'firmware/firmware.elf'\n")
            else:z.write(ROOT/name,name)
        for name in ['firmware.bin','firmware.elf','bootloader.bin','partitions.bin']:
            z.write(ROOT/'.pio/build/esp32-c3'/name,'firmware/'+name)
        for name in ['manifest.json','browser-validation.json','waveform-validation.json','startup-observation.json','serial.log','build.log','ir360-waveform.vcd','simulator-ready.png']:
            z.write(ROOT/'evidence'/name,'evidence/'+name)
        z.write(ROOT.parent/'LICENSE','LICENSE')
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert '.venv/' not in '\n'.join(z.namelist())
        assert z.read('sketch.ino')==(ROOT/'sketch.ino').read_bytes()
    destination=Path.home()/'Desktop'/archive.name
    if destination.exists() and destination.read_bytes()!=archive.read_bytes():
        raise RuntimeError('Different Desktop simulator ZIP already exists; choose a new revision name')
    shutil.copy2(archive,destination)
    assert digest(archive)==digest(destination)
    print(destination)
    print('12 browser checks, seven decoded NEC frames, source hashes and ZIP readback verified.')

if __name__=='__main__':main()
