#!/usr/bin/env python3
"""Restore only exact owner-provided runtime assets, never release scripts."""
from pathlib import Path
import argparse, hashlib, zipfile
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('archive',type=Path)
args=parser.parse_args()
expected={n:d for d,n in (line.split('  ',1) for line in (root/'qa/deployed-assets.sha256').read_text().splitlines()) if n.startswith('vendor/')}
verified={}
with zipfile.ZipFile(args.archive.expanduser()) as z:
 for name,digest in expected.items():
  candidates=[n for n in z.namelist() if n.endswith('/cloud-assets/'+name) or n=='cloud-assets/'+name]
  if len(candidates)!=1:raise SystemExit('Missing or ambiguous exact asset: '+name)
  raw=z.read(candidates[0])
  if hashlib.sha256(raw).hexdigest()!=digest:raise SystemExit('Asset hash mismatch: '+name)
  verified[name]=raw
for name,raw in verified.items():
 p=root/'cloud-assets'/name
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_bytes(raw)
print('Verified and restored',len(verified),'vendor files. Git ignores this directory.')
