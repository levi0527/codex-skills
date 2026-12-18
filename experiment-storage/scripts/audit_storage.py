#!/usr/bin/env python3
"""Read-only, inode-aware allocation and exact-duplicate audit. Never deletes files."""
import argparse, collections, hashlib, json, os, pathlib, stat, time

def signature(s):
    return (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)

def audit(root, min_bytes=1024**2, duplicates=False, max_hash_bytes=None, exclude=()):
    requested_root = pathlib.Path(os.path.abspath(root))
    root = pathlib.Path(root).resolve(strict=True)
    if not root.is_dir(): raise ValueError('root must be a directory')
    device = root.stat().st_dev
    # Only the explicitly selected root may be an alias. Excluding a symlink
    # below that root must not silently exclude evidence at its destination.
    excluded = set()
    for item in exclude:
        path = pathlib.Path(os.path.abspath(item))
        if path.is_relative_to(requested_root):
            path = root / path.relative_to(requested_root)
        excluded.add(str(path))
    seen = set(); records = {}; by_size = collections.defaultdict(list)
    allocated = 0; apparent = 0; path_allocated = 0; directory_allocated = 0
    files = 0; links = 0; mounted = []; errors = []; changed = []
    top = collections.Counter(); extensions = collections.Counter()
    stack = [root]
    while stack:
        directory = stack.pop()
        try:
            entries = list(os.scandir(directory))
        except OSError as e:
            errors.append(str(e)); continue
        for entry in entries:
            if entry.path in excluded: continue
            try: s = entry.stat(follow_symlinks=False)
            except OSError as e: errors.append(str(e)); continue
            if s.st_dev != device:
                mounted.append(entry.path); continue
            rel = os.path.relpath(entry.path, root); inode = (s.st_dev, s.st_ino)
            b = s.st_blocks * 512; path_allocated += b
            if stat.S_ISDIR(s.st_mode): stack.append(pathlib.Path(entry.path))
            if inode in seen:
                if inode in records: records[inode]['paths'].append(rel)
                continue
            seen.add(inode); allocated += b; apparent += s.st_size
            top[rel.split(os.sep)[0]] += b
            if stat.S_ISLNK(s.st_mode): links += 1; continue
            if stat.S_ISDIR(s.st_mode): directory_allocated += b; continue
            if not stat.S_ISREG(s.st_mode): continue
            files += 1; extensions[pathlib.Path(entry.name).suffix or '(none)'] += b
            if duplicates and s.st_size >= min_bytes:
                r = dict(paths=[rel], size=s.st_size, allocated_bytes=b, dev=s.st_dev,
                         ino=s.st_ino, nlink=s.st_nlink, mode=s.st_mode, uid=s.st_uid,
                         gid=s.st_gid, mtime_ns=s.st_mtime_ns, ctime_ns=s.st_ctime_ns)
                records[inode] = r; by_size[s.st_size].append(r)
    root_blocks = root.stat().st_blocks * 512
    allocated += root_blocks; directory_allocated += root_blocks
    sampled = collections.defaultdict(list); hash_bytes = 0; hashed_files = 0
    def digest(r, sample):
        p = root / r['paths'][0]
        try:
            before = p.lstat()
            if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (r['dev'],r['ino'],r['size'],r['mtime_ns'],r['ctime_ns']):
                changed.append(str(p)); return None
            fd = os.open(p, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0))
            with os.fdopen(fd, 'rb') as f:
                if signature(os.fstat(f.fileno())) != signature(before):
                    changed.append(str(p)); return None
                h = hashlib.sha256()
                if sample:
                    for pos in sorted({0, max(0, r['size']//2-32768), max(0,r['size']-65536)}):
                        f.seek(pos); h.update(f.read(65536))
                else:
                    for chunk in iter(lambda: f.read(8*1024**2), b''): h.update(chunk)
                after = os.fstat(f.fileno())
            if signature(after) != signature(before) or signature(p.lstat()) != signature(before):
                changed.append(str(p)); return None
            return h.hexdigest()
        except OSError as e: errors.append(str(e)); return None
    for size, group in by_size.items():
        if len(group) < 2: continue
        for r in group:
            h = digest(r, True)
            if h: sampled[(size,h)].append(r)
    matches = collections.defaultdict(list); skipped_hash_bytes = 0
    for key, group in sorted(sampled.items()):
        if len(group) < 2: continue
        cost = sum(r['size'] for r in group)
        if max_hash_bytes is not None and hash_bytes + cost > max_hash_bytes:
            skipped_hash_bytes += cost; continue
        for r in group:
            h = digest(r, False); hash_bytes += r['size']; hashed_files += 1
            if h: matches[(r['size'],h)].append(r)
    groups = []
    for (size,h), group in matches.items():
        if len(group) < 2: continue
        for r in group: r['all_hardlink_paths_in_scope'] = len(r['paths']) == r['nlink']
        # At least one inode must remain. This is an upper bound: reflink sharing,
        # open handles, snapshots and external hardlinks need a separate review.
        eligible = [r['allocated_bytes'] for r in group if r['all_hardlink_paths_in_scope']]
        bound = sum(eligible)
        if len(eligible) == len(group): bound -= min(eligible)
        groups.append(dict(size_bytes=size, sha256=h, distinct_inodes=len(group),
                           removable_allocated_bytes_upper_bound=bound, members=group))
    groups.sort(key=lambda r:r['removable_allocated_bytes_upper_bound'], reverse=True)
    fs=os.statvfs(root)
    return dict(root=str(root), timestamp_unix=time.time(), min_duplicate_bytes=min_bytes,
                allocated_bytes_unique_inodes=allocated, apparent_bytes_unique_inodes=apparent,
                allocated_bytes_without_hardlink_dedup=path_allocated+root_blocks,
                directory_allocated_bytes=directory_allocated, regular_file_inodes=files,
                symlink_inodes_not_followed=links, excluded_paths=sorted(excluded), other_device_paths=mounted,
                top_allocated_bytes=dict(top.most_common()), extension_allocated_bytes=dict(extensions.most_common()),
                duplicate_scan_requested=duplicates, fully_hashed_bytes=hash_bytes, fully_hashed_files=hashed_files,
                hash_budget_skipped_bytes=skipped_hash_bytes, duplicate_groups=groups,
                duplicate_savings_upper_bound_bytes=sum(g['removable_allocated_bytes_upper_bound'] for g in groups),
                scan_complete_within_declared_scope=not errors and not changed and not skipped_hash_bytes,
                errors=errors, changed_files=changed,
                filesystem=dict(total_bytes=fs.f_blocks*fs.f_frsize,available_bytes=fs.f_bavail*fs.f_frsize),
                warning='Exact hashes establish equal content, not deletion authority. Savings are an upper bound; allocation accounting does not detect reflink/snapshot sharing. No mutations performed.')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('root');p.add_argument('--output',required=True)
    p.add_argument('--duplicates',action='store_true');p.add_argument('--min-bytes',type=int,default=1024**2)
    p.add_argument('--max-hash-bytes',type=int);p.add_argument('--exclude',action='append',default=[])
    a=p.parse_args()
    if a.min_bytes<0 or (a.max_hash_bytes is not None and a.max_hash_bytes<0):p.error('byte limits must be nonnegative')
    out=pathlib.Path(a.output).absolute()
    if out.exists():p.error('output exists; choose a new report path')
    if out.resolve()==pathlib.Path(a.root).resolve():p.error('output cannot be the scan root')
    report=audit(a.root,a.min_bytes,a.duplicates,a.max_hash_bytes,a.exclude)
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('x') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps({k:v for k,v in report.items() if k in ['allocated_bytes_unique_inodes','regular_file_inodes','fully_hashed_bytes','duplicate_savings_upper_bound_bytes','scan_complete_within_declared_scope','hash_budget_skipped_bytes']},ensure_ascii=False))
if __name__=='__main__':main()
