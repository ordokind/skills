#!/usr/bin/env python3
"""Audit local Agent Skills and compare two metadata snapshots."""

import argparse
from collections import Counter
import hashlib
import heapq
import json
from pathlib import Path
import math
import os
import re
import stat
import sys

MIB = 1024 * 1024
SCHEMA = 1
BASELINE_LIMIT = 8 * MIB
SKIP = {'.git', '.private'}
TRANSIENT_SCRIPT = re.compile(r'(?:^|[-_.])(sync|fetch|download|bootstrap)(?:[-_.]|$)', re.I)
SCRIPT_SUFFIXES = {'.py', '.sh', '.ps1', '.js', '.mjs', '.ts', '.rb', '.bat'}
ID_PATTERN = re.compile(r'[0-9a-f]{24}')
METRICS = ('bytes', 'allocated_bytes', 'files', 'csv_bytes', 'csv_files')


def identity(kind, path):
    digest = hashlib.sha256()
    digest.update(kind + b'\0' + os.fsencode(path))
    return digest.hexdigest()[:24]


def positive_mib(value):
    try:
        size = float(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError('expected a positive number of MiB') from error
    if not math.isfinite(size) or size <= 0 or not math.isfinite(size * MIB):
        raise argparse.ArgumentTypeError('expected a positive number of MiB')
    return size


def read_baseline(path, root_id):
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    with os.fdopen(os.open(path, flags), 'rb') as source:
        info = os.fstat(source.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > BASELINE_LIMIT:
            raise ValueError('invalid baseline')
        raw = source.read(BASELINE_LIMIT + 1)
    if len(raw) > BASELINE_LIMIT:
        raise ValueError('invalid baseline')
    snapshot = json.loads(raw)
    if (not isinstance(snapshot, dict) or snapshot.get('schema') != SCHEMA
            or snapshot.get('root_id') != root_id or snapshot.get('complete') is not True
            or not isinstance(snapshot.get('skills'), list)):
        raise ValueError('invalid baseline')
    previous = {}
    for skill in snapshot['skills']:
        if not isinstance(skill, dict):
            raise ValueError('invalid baseline')
        key = skill.get('id')
        if not isinstance(key, str) or not ID_PATTERN.fullmatch(key) or key in previous:
            raise ValueError('invalid baseline')
        counts = {field: skill.get(field) for field in METRICS}
        if any(type(value) is not int or not 0 <= value < 2**80 for value in counts.values()):
            raise ValueError('invalid baseline')
        previous[key] = counts
    if not previous:
        raise ValueError('invalid baseline')
    return previous


def scan(root, top, show_paths):
    skills, owners, folders = {}, {}, Counter()
    largest = []
    skipped_links = 0
    errors = 0

    def walk_error(_error):
        nonlocal errors
        errors += 1

    for directory, subdirs, filenames, descriptor in os.fwalk(
        root, topdown=True, onerror=walk_error, follow_symlinks=False,
    ):
        subdirs[:] = sorted(name for name in subdirs if name not in SKIP)
        relative = os.path.relpath(directory, root)
        current = owners.get(os.path.dirname(directory))
        files = {}
        for name in sorted(set(subdirs).union(filenames).difference(SKIP)):
            try:
                info = os.stat(name, dir_fd=descriptor, follow_symlinks=False)
            except OSError:
                errors += 1
                if name in subdirs:
                    subdirs.remove(name)
                continue
            if stat.S_ISLNK(info.st_mode):
                skipped_links += 1
                if name in subdirs:
                    subdirs.remove(name)
            elif stat.S_ISREG(info.st_mode):
                files[name] = info

        if 'SKILL.md' in files:
            current = identity(b'skill', relative)
            folder = os.path.basename(directory).casefold()
            folders[folder] += 1
            skills[current] = {
                'id': current,
                **dict.fromkeys(METRICS, 0),
                'resource_sync_hint': False,
                'folder_key': folder,
            }
            if show_paths:
                skills[current]['path'] = relative
        owners[directory] = current
        if current is None:
            continue
        skill = skills[current]
        for name, info in files.items():
            path = os.path.join(relative, name) if relative != '.' else name
            allocated = info.st_blocks * 512
            skill['bytes'] += info.st_size
            skill['allocated_bytes'] += allocated
            skill['files'] += 1
            suffix = Path(name).suffix.casefold()
            if suffix == '.csv':
                skill['csv_bytes'] += info.st_size
                skill['csv_files'] += 1
            if 'scripts' in Path(path).parts[:-1] and suffix in SCRIPT_SUFFIXES:
                skill['resource_sync_hint'] |= bool(TRANSIENT_SCRIPT.search(name))
            file_id = identity(b'file', path)
            item = (info.st_size, file_id, allocated, current, path if show_paths else '')
            if len(largest) < top:
                heapq.heappush(largest, item)
            elif item > largest[0]:
                heapq.heapreplace(largest, item)

    for skill in skills.values():
        skill['duplicate_folder'] = folders[skill.pop('folder_key')] > 1
    files = []
    for size, file_id, allocated, owner, path in sorted(largest, reverse=True):
        item = {'id': file_id, 'skill_id': owner, 'bytes': size, 'allocated_bytes': allocated}
        if show_paths:
            item['path'] = path
        files.append(item)
    return skills, files, skipped_links, errors


def compare(skills, previous, limit):
    changes, findings = [], []
    for key in sorted(skills.keys() | previous.keys()):
        after = skills.get(key)
        before = previous.get(key)
        delta = {
            field: (after[field] if after else 0) - (before[field] if before else 0)
            for field in METRICS
        }
        if any(delta.values()) or after is None or before is None:
            state = 'added' if before is None else 'removed' if after is None else 'changed'
            changes.append({'skill_id': key, 'state': state, **delta})
        if delta['bytes'] > limit:
            findings.append({'type': 'growth', 'skill_id': key})
    return changes, findings


def emit(payload):
    print(json.dumps(payload, ensure_ascii=True, separators=(',', ':')))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory')
    parser.add_argument('--max-mib', type=positive_mib, default=50)
    parser.add_argument('--growth-mib', type=positive_mib, default=5)
    parser.add_argument('--top', type=int, choices=range(1, 101), default=5, metavar='1..100')
    parser.add_argument('--baseline', type=Path)
    parser.add_argument('--show-paths', action='store_true', help='include paths for local terminal use')
    args = parser.parse_args()

    if not hasattr(os, 'fwalk') or not hasattr(os, 'O_NOFOLLOW'):
        emit({'schema': SCHEMA, 'complete': False, 'error': 'UNSUPPORTED_PLATFORM'})
        return 2

    root = os.path.abspath(args.directory)
    try:
        root_stat = os.lstat(root)
        if not stat.S_ISDIR(root_stat.st_mode) or os.path.basename(root) in SKIP:
            raise ValueError('not a real directory')
    except (OSError, ValueError):
        emit({'schema': SCHEMA, 'complete': False, 'error': 'INVALID_ROOT'})
        return 2
    root_id = identity(b'root', f'{root_stat.st_dev}:{root_stat.st_ino}:{root}')
    try:
        previous = read_baseline(args.baseline, root_id) if args.baseline else None
    except (OSError, ValueError, RecursionError):
        emit({'schema': SCHEMA, 'complete': False, 'error': 'INVALID_BASELINE'})
        return 2

    try:
        skills, files, skipped, errors = scan(root, args.top, args.show_paths)
        current_root = os.lstat(root)
        if (current_root.st_dev, current_root.st_ino) != (root_stat.st_dev, root_stat.st_ino):
            raise ValueError('root was replaced')
    except (OSError, ValueError, RecursionError):
        emit({'schema': SCHEMA, 'complete': False, 'error': 'INCOMPLETE_SCAN'})
        return 2

    findings = []
    for key, skill in skills.items():
        if skill['bytes'] > args.max_mib * MIB:
            findings.append({'type': 'oversize', 'skill_id': key})
        if skill['duplicate_folder']:
            findings.append({'type': 'duplicate-folder', 'skill_id': key})
    complete = errors == 0 and bool(skills or previous)
    report = {
        'schema': SCHEMA,
        'root_id': root_id,
        'complete': complete,
        'skills': sorted(skills.values(), key=lambda skill: (-skill['bytes'], skill['id'])),
        'largest': files,
        'skipped_links': skipped,
        'scan_errors': errors,
        'findings': findings,
    }
    if not complete:
        report['error'] = 'INCOMPLETE_SCAN' if errors else 'NO_SKILLS'
    elif previous is not None:
        report['changes'], growth = compare(skills, previous, args.growth_mib * MIB)
        findings.extend(growth)
    emit(report)
    return 2 if not complete else 1 if findings else 0


if __name__ == '__main__':
    sys.exit(main())
