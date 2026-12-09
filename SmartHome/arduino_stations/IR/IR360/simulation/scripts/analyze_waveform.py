#!/usr/bin/env python3
"""Independently decode NEC TX frames from Wokwi's GPIO VCD recording."""
import argparse,json,re,statistics
from pathlib import Path

def analyze(path):
    raw=path.read_text();scale=re.search(r'\$timescale\s+(\d+)\s*(ns|us|ps)\s+\$end',raw)
    if not scale:raise ValueError('Unsupported VCD timescale')
    factor=int(scale[1])*{'ns':.001,'us':1.,'ps':.000001}[scale[2]]
    wires={name:code for code,name in re.findall(r'\$var wire 1 (\S+) (D\d+) \$end',raw)}
    events={name:[] for name in wires};reverse={v:k for k,v in wires.items()};time=0
    for line in raw.splitlines():
        if line.startswith('#'):time=int(line[1:])*factor
        elif len(line)>=2 and line[0] in '01' and line[1:] in reverse:
            events[reverse[line[1:]]].append((time,int(line[0])))
    tx=events['D0'];activity=events['D2'];windows=[];start=None
    for t,value in activity:
        if value:start=t
        elif start is not None:windows.append((start,t));start=None
    frames=[];all_periods=[];all_duties=[]
    for lo,hi in windows:
        sequence=[(t,v) for t,v in tx if lo<=t<=hi]
        pulses=[];rise=None
        for t,v in sequence:
            if v:rise=t
            elif rise is not None:pulses.append((rise,t));rise=None
        assert pulses,'No TX pulses inside activity window'
        marks=[];mark=[pulses[0]]
        for pulse in pulses[1:]:
            if pulse[0]-mark[-1][1] > 100:marks.append(mark);mark=[]
            mark.append(pulse)
        marks.append(mark)
        for mark in marks:
            for left,right in zip(mark,mark[1:]):
                period=right[0]-left[0]
                all_periods.append(period);all_duties.append((left[1]-left[0])/period)
        assert len(marks)==34,('Wrong NEC mark count',len(marks))
        leader=marks[0][-1][1]-marks[0][0][0]
        gap=marks[1][0][0]-marks[0][-1][1]
        assert 8500<=leader<=9500 and 4200<=gap<=5000,(leader,gap)
        bits=[]
        for i in range(1,33):
            width=marks[i][-1][1]-marks[i][0][0]
            space=marks[i+1][0][0]-marks[i][-1][1]
            assert 400<=width<=750,width
            assert 400<=space<=1900,space
            bits.append(int(space>1100))
        value=sum(bit<<i for i,bit in enumerate(bits));b=[(value>>(8*i))&255 for i in range(4)]
        assert b[0]^b[1]==255 and b[2]^b[3]==255,b
        duration=marks[-1][-1][1]-marks[0][0][0]
        assert duration<120000,duration
        assert sequence[-1][1]==0,'TX did not return low'
        frames.append({'address':b[0],'command':b[2],'bytes_hex':[f'{a:02X}' for a in b],
                       'duration_us':round(duration,2),'marks':len(marks)})
    assert len(frames)==7,('Expected seven transmissions in browser test',len(frames))
    assert [(f['address'],f['command']) for f in frames]==[(0x42,0x11),(0x42,0x4A),(0x42,0x55),(0x42,0x40),(0,0xE2),(0x42,0x55),(0x42,0x10)]
    period=statistics.median(all_periods);duty=statistics.median(all_duties)
    assert 36000<=1e6/period<=40000
    assert .28<=duty<=.38
    boot_high=None
    if tx and tx[0][1]==1:
        boot_high=next((t for t,v in tx if v==0),None)
    return {'pass':True,'carrier_hz_median':round(1e6/period,2),'carrier_duty_percent_median':round(duty*100,2),
            'frames':frames,'tx_final_low':tx[-1][1]==0,
            'initial_virtual_gpio_high_until_us':round(boot_high,2) if boot_high else None,
            'limits':'Digital GPIO simulation only. Startup HIGH precedes sketch configuration; physical gate bias/pulldowns are not modeled.'}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('vcd',type=Path);parser.add_argument('--output',type=Path)
    args=parser.parse_args();result=analyze(args.vcd);text=json.dumps(result,indent=2)+'\n'
    if args.output:args.output.write_text(text)
    print(text,end='')
