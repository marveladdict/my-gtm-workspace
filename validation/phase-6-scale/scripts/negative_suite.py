#!/usr/bin/env python3
"""Record each security/reliability test outcome, including rejection fixtures."""
import io
import json
from pathlib import Path
import sys
import time
import unittest

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'tests'))
BASE=ROOT/'validation/phase-6-scale'


class Recorder(unittest.TextTestResult):
    def __init__(self,*args,**kwargs):super().__init__(*args,**kwargs);self.rows=[]
    def startTest(self,test):self.start=time.perf_counter();super().startTest(test)
    def addSuccess(self,test):self.rows.append({'test':test.id(),'status':'PASS','seconds':time.perf_counter()-self.start});super().addSuccess(test)
    def addFailure(self,test,err):self.rows.append({'test':test.id(),'status':'FAIL','details':self._exc_info_to_string(err,test)});super().addFailure(test,err)
    def addError(self,test,err):self.rows.append({'test':test.id(),'status':'ERROR','details':self._exc_info_to_string(err,test)});super().addError(test,err)


if __name__=='__main__':
    suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name)
                             for name in ('test_run_authorization','test_multi_skill','test_phase6_reliability'))
    stream=io.StringIO();result=unittest.TextTestRunner(stream=stream,verbosity=2,resultclass=Recorder).run(suite)
    (BASE/'failures/negative-unittest.txt').write_text(stream.getvalue())
    (BASE/'failures/negative-results.json').write_text(json.dumps({'tests_run':result.testsRun,'failures':len(result.failures),
        'errors':len(result.errors),'skipped':len(result.skipped),'tests':result.rows,
        'scope':'Temporary integrity/authorization fixtures grant no model,tool or external permission. Historical outputs are mutation fixtures,not new GTM executions.'},indent=2)+'\n')
    print(result.testsRun,'tests;',len(result.failures),'failures;',len(result.errors),'errors')
    sys.exit(not result.wasSuccessful())
