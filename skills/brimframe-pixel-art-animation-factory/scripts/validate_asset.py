#!/usr/bin/env python3
"""Structural checks only. Requires Pillow. Run: python validate_asset.py path/to/asset-manifest.json"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
from PIL import Image


def validate(path):
    root = path.resolve().parent
    m = json.loads(path.read_text(encoding='utf-8'))
    errors = []
    def fail(msg): errors.append(msg)
    def resolve(relative):
        p = (root / relative).resolve()
        if not p.is_relative_to(root):
            raise ValueError(f'path outside asset folder: {relative}')
        return p
    asset = m['asset_id']
    if not re.fullmatch(r'[a-z0-9_]+', asset): fail('invalid asset_id')
    w, h = m['canvas']; x, y = m['anchor']
    if not all(type(v) is int for v in (w,h,x,y)) or not (w>0 and h>0 and 0<=x<w and 0<=y<h): fail('invalid canvas or anchor')
    try:
        master = resolve(m['master'])
        if hashlib.sha256(master.read_bytes()).hexdigest() != m['master_sha256']: fail('master SHA-256 mismatch')
    except (OSError, ValueError) as e: fail(str(e))
    prov = m['provenance']
    if not all(str(prov.get(k,'')).strip() for k in ('creator','license','source')) or prov.get('commercial_use_reviewed') is not True: fail('provenance not documented/reviewed')
    seen=set()
    for clip in m['clips']:
        a,d=clip['action'],clip['direction']; key=(a,d)
        if key in seen: fail(f'duplicate clip {key}')
        seen.add(key)
        if not isinstance(clip['fps'],(int,float)) or not 0<clip['fps']<=60: fail(f'invalid FPS {key}')
        if not clip['frames']: fail(f'empty clip {key}')
        for i, relative in enumerate(clip['frames']):
            try:
                p=resolve(relative)
                if p.name != f'{asset}__{a}__{d}__{i:03}.png': fail(f'noncontiguous or invalid frame name: {relative}')
                with Image.open(p) as im:
                    im.load()
                    if im.format!='PNG' or im.mode!='RGBA': fail(f'expected RGBA PNG: {relative}')
                    if im.size!=(w,h): fail(f'canvas mismatch: {relative}')
                    if im.mode=='RGBA':
                        lo,hi=im.getchannel('A').getextrema()
                        if hi==0: fail(f'empty image: {relative}')
                        if m.get('alpha_required') and lo!=0: fail(f'no transparent pixel: {relative}')
            except (OSError,ValueError) as e: fail(f'{relative}: {e}')
    expected={(a,d) for a in m['required_actions'] for d in m['required_directions']}
    for key in sorted(expected-seen): fail(f'missing required clip {key}')
    return errors

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('manifest',type=Path); args=ap.parse_args()
    try: errors=validate(args.manifest)
    except (OSError, ValueError, KeyError, TypeError) as exc: errors=[f'invalid manifest: {exc}']
    if errors:
        print('\n'.join('FAIL: '+e for e in errors)); sys.exit(1)
    print('PASS: structural checks only; visual, licensing and Defold runtime review still required.')
