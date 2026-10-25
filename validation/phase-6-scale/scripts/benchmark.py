#!/usr/bin/env python3
"""Standard-library deterministic workload measurement; never model application."""
from collections import Counter
from copy import deepcopy
import gc
import hashlib
import json
import math
from pathlib import Path
import platform
import statistics
import sys
import time
import tracemalloc

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from hub.engine import Hub
from hub.multi_skill import prepare
from hub.skill_use import document_hash
from evaluate import BASE,call,dump


def stats(samples,total):
    ordered=sorted(samples)
    return {'total_seconds':total,'mean_seconds':statistics.mean(samples),
            'median_seconds':statistics.median(samples),'p95_seconds':ordered[math.ceil(.95*len(ordered))-1],
            'p95_method':'nearest rank, ceil(0.95*n)', 'requests':len(samples)}


def main():
    freeze=json.loads((BASE/'reports/freeze-manifest.json').read_text())
    assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==sha for p,sha in freeze['files'].items())
    startup=time.perf_counter();hub=Hub();startup=time.perf_counter()-startup
    discovery=json.loads((BASE/'discovery/cases.json').read_text())
    planning=json.loads((BASE/'planning/cases.json').read_text())
    report={'environment':{'python':sys.version,'platform':platform.platform(),'hub_startup_seconds':startup,
                           'scope':'Single local process, sequential warm Hub; tracemalloc enabled. No network/model/service. No production-throughput inference.'},
            'evaluation_cases':{'discovery':120,'planning':30},'batches':[]}
    seen={'discovery':{},'planning':{}}
    for layer,cases in (('discovery',discovery),('planning',planning)):
        for size in (10,50,120,500):
            gc.collect();tracemalloc.start();latencies=[];outcomes=[];inconsistent=0;unexpected=[];unique=set();start=time.perf_counter()
            for i in range(size):
                case=cases[i%len(cases)];variant=(i//len(cases))%4
                # Semantically identical whitespace variations, explicitly load inputs.
                request=('',' ','\n','  ')[variant]+case['request']+('',' ','\n','  ')[variant]
                key=document_hash({'id':case['id'],'request':request});unique.add(key)
                before=time.perf_counter()
                try:
                    if layer=='discovery':result=hub.discover(request)
                    else:result=prepare(hub,request,deepcopy(case['brief']),deepcopy(case['design']),
                                        authorization_id=case['authorization_id'],run_id='unapproved-benchmark',run_dir=ROOT/'work/benchmark')
                    outcome=result.get('status','response');signature=document_hash(result)
                    if layer=='planning' and case['error_contains']:unexpected.append({'index':i,'reason':'Expected rejection but received plan'})
                except (ValueError,TypeError,KeyError,OSError) as error:
                    outcome='expected_rejection' if layer=='planning' and case['error_contains'] and case['error_contains'] in str(error) else 'unexpected_exception'
                    signature=document_hash([type(error).__name__,str(error)])
                    if outcome=='unexpected_exception':unexpected.append({'index':i,'error':repr(error)})
                latencies.append(time.perf_counter()-before);outcomes.append(outcome)
                if key in seen[layer] and signature!=seen[layer][key]:inconsistent+=1
                seen[layer][key]=signature
            total=time.perf_counter()-start;current,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
            report['batches'].append({'layer':layer,**stats(latencies,total),'unique_base_cases':min(size,len(cases)),
                'unique_load_strings':len(unique),'outcomes':dict(Counter(outcomes)),
                'success_count':size-len(unexpected),'failure_count':len(unexpected),'unexpected_errors':unexpected,
                'inconsistent_repeated_inputs':inconsistent,'traced_peak_bytes':peak,
                'latencies_seconds':latencies})
            print(layer,size,'done',round(total,3),'s',flush=True)
    repeated=[]
    for case in discovery[:10]:
        values=[document_hash(hub.discover(case['request'])) for _ in range(5)]
        repeated.append({'id':case['id'],'repeats':5,'consistent':len(set(values))==1})
    report['explicit_repeat_test']=repeated
    dump(BASE/'stress/warm-results.json',report)
    cold=[]
    for case in discovery[:10]:cold.append(call(['discover',case['request'],'--json']))
    dump(BASE/'stress/cold-cli-results.json',{'scope':'10 cold CLI discovery invocations, includes Python/Hub startup and JSON rendering.',
         **stats([r['elapsed_seconds'] for r in cold],sum(r['elapsed_seconds'] for r in cold)),
         'errors':sum(r['returncode']!=0 for r in cold),'raw':cold})


if __name__=='__main__':main()
