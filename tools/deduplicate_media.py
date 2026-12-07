#!/usr/bin/env python3
"""Centralize byte-identical media and rewrite local references deterministically."""
from __future__ import annotations
from collections import defaultdict
from pathlib import Path
import hashlib, os, shutil

ROOT=Path(__file__).resolve().parents[1]
SHARED=ROOT/'static/assets/shared/deduplicated'
MEDIA={'.png','.gif','.jpg','.jpeg','.webp','.svg','.pdf'}
TEXT={'.html','.css','.js','.mjs','.md','.json','.py','.txt'}

def digest(p:Path)->str: return hashlib.sha256(p.read_bytes()).hexdigest()

def groups():
    by=defaultdict(list)
    for p in ROOT.rglob('*'):
        if p.is_file() and p.suffix.lower() in MEDIA:
            by[digest(p)].append(p)
    return [(h,ps) for h,ps in by.items() if len(ps)>1]

def choose_or_create(h, ps):
    existing=[p for p in ps if 'static/assets/shared/' in p.relative_to(ROOT).as_posix()]
    if existing:
        return sorted(existing,key=lambda p:(len(p.name),p.as_posix()))[0], False
    SHARED.mkdir(parents=True,exist_ok=True)
    names=defaultdict(int)
    for p in ps: names[p.name]+=1
    preferred=sorted(ps,key=lambda p:(-names[p.name],len(p.name),p.name))[0]
    target=SHARED/preferred.name
    if target.exists() and digest(target)!=h:
        target=SHARED/f'{preferred.stem}-{h[:8]}{preferred.suffix.lower()}'
    if not target.exists(): shutil.copy2(preferred,target)
    return target, True

def rewrite(old_paths, canonical):
    touched=0
    for text in ROOT.rglob('*'):
        if not text.is_file() or text.suffix.lower() not in TEXT: continue
        try: s=text.read_text(encoding='utf-8')
        except UnicodeDecodeError: continue
        original=s
        canon_repo=canonical.relative_to(ROOT).as_posix()
        canon_rel=os.path.relpath(canonical,text.parent).replace(os.sep,'/')
        for old in old_paths:
            if old==canonical: continue
            old_repo=old.relative_to(ROOT).as_posix()
            old_rel=os.path.relpath(old,text.parent).replace(os.sep,'/')
            replacements={old_repo:canon_repo, old_rel:canon_rel}
            if not old_rel.startswith('../'):
                replacements['./'+old_rel]='./'+canon_rel if not canon_rel.startswith('../') else canon_rel
            for a,b in replacements.items(): s=s.replace(a,b)
        if s!=original:
            text.write_text(s,encoding='utf-8'); touched+=1
    return touched

def main():
    gs=groups(); saved=0; removed=0; touched=0
    for h,ps in sorted(gs,key=lambda item:item[0]):
        size=ps[0].stat().st_size
        canonical,created=choose_or_create(h,ps)
        touched+=rewrite(ps,canonical)
        for p in ps:
            if p==canonical: continue
            if p.exists(): p.unlink(); removed+=1; saved+=size
    print(f'groups={len(gs)} removed={removed} text_files_rewritten={touched} redundant_bytes_removed={saved}')

if __name__=='__main__': main()
