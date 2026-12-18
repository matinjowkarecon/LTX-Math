#!/usr/bin/env python3
"""Offline verification; no credentials, deployment or network required."""
from pathlib import Path
import subprocess, sys, shutil, hashlib
root=Path(__file__).resolve().parents[1]
def run(*args):
 print('RUN:', ' '.join(map(str,args)), flush=True)
 subprocess.run(args,cwd=root,check=True)
if not shutil.which('node'): raise SystemExit('Install Node.js first.')
for line in (root/'qa/deployed-assets.sha256').read_text().splitlines():
 expected,name=line.split('  ',1)
 p=root/'cloud-assets'/name
 if name.startswith('vendor/') and not p.exists():continue
 if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=expected:
  raise SystemExit('Release asset hash mismatch: '+name)
run(sys.executable,'-m','unittest','discover','-s','tests','-q')
for script in ('test-core.cjs','test-startup.cjs'):
 run('node','qa/'+script,'cloud-assets')
for script in ('backend-check.py','compiler-check.py','library-test.py'):
 run(sys.executable,'qa/'+script,'.')
run(sys.executable,'qa/test_backend_snapshot.py')
for p in sorted((root/'cloud-assets').glob('*.js')):
 run('node','--check',str(p))
print('OFFLINE CHECKS PASS')
