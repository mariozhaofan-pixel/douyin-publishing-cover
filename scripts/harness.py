#!/usr/bin/env python3
"""Local CLI. Run from any directory; paths in imports are relative to input files."""
import argparse
import json
import sqlite3
import sys
from pathlib import Path

import harness_core as core


def parser():
    p = argparse.ArgumentParser(description='抖音发布共创、本地缩略图、案例及复盘工具；不发布、不联网')
    sub = p.add_subparsers(dest='command', required=True)
    for name in ('init', 'check', 'ingest', 'outcomes', 'prepare', 'lint', 'feedback', 'platform-check',
                 'review-init', 'review-record', 'review-status', 'learn', 'promote', 'rollback', 'gallery', 'preview', 'history'):
        s = sub.add_parser(name)
        if name not in ('lint', 'preview'): s.add_argument('--workspace', required=True)
        if name in ('ingest', 'outcomes', 'prepare', 'lint', 'feedback', 'platform-check', 'review-init',
                    'review-record', 'review-status', 'learn', 'promote', 'rollback'):
            s.add_argument('--input', required=True, help='UTF-8 JSON；ingest/outcomes也接受CSV')
        if name not in ('gallery', 'preview'): s.add_argument('--out', help='可选JSON输出；只写新文件')
        if name == 'ingest': s.add_argument('--allow-demo', action='store_true')
        if name in ('promote', 'rollback'):
            s.add_argument('--by', required=True); s.add_argument('--reason', required=True)
            s.add_argument('--authorization-ref', required=True, help='实际用户授权引用；此字段不验证身份')
        if name == 'rollback': s.add_argument('--revision', type=int, required=True, help='0恢复空权重')
        if name == 'gallery':
            s.add_argument('--out', required=True); s.add_argument('--creator-id'); s.add_argument('--content-type', choices=core.KINDS)
        if name == 'history':
            s.add_argument('--creator-id', required=True)
            s.add_argument('--kind', required=True, choices=('case', 'outcome', 'feedback', 'review', 'strategy', 'proposal'))
            s.add_argument('--id', help='可选记录id，按记录范围过滤全部修订')
        if name == 'preview':
            s.add_argument('--images', nargs='+', required=True); s.add_argument('--out-dir', required=True)
            s.add_argument('--width', type=int, default=320); s.add_argument('--title'); s.add_argument('--font')
    return p


def main(argv=None):
    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
    args = parser().parse_args(argv)
    try:
        command = args.command
        data = core.read(args.input) if hasattr(args, 'input') else None
        # Preflight output before any database mutation, so an output conflict is not a partial command.
        if getattr(args, 'out', None) and command != 'gallery' and Path(args.out).exists():
            raise ValueError('JSON输出已存在，请使用新文件名')
        w = getattr(args, 'workspace', None)
        base = Path(args.input).resolve().parent if hasattr(args, 'input') else None
        if command == 'init': result = core.init(w)
        elif command == 'check': result = core.check(w)
        elif command == 'ingest': result = core.ingest(w, data, base, args.allow_demo)
        elif command == 'outcomes': result = core.outcomes(w, data)
        elif command == 'prepare': result = core.prepare(w, data)
        elif command == 'lint': result = core.lint_pair(data)
        elif command == 'feedback': result = core.feedback(w, data)
        elif command == 'platform-check': result = core.platform_fact(w, data)
        elif command == 'review-init': result = core.review_init(w, data)
        elif command == 'review-record': result = core.review_record(w, data, base)
        elif command == 'review-status': result = core.review_status(w, data)
        elif command == 'learn': result = core.learn(w, data)
        elif command in ('promote', 'rollback'):
            auth = {k: getattr(args, k) for k in ('by', 'reason', 'authorization_ref')}
            result = core.promote(w, data, auth) if command == 'promote' else core.rollback(w, data, args.revision, auth)
        elif command == 'gallery': result = core.gallery(w, args.out, args.creator_id, args.content_type)
        elif command == 'history': result = core.history(w, args.creator_id, args.kind, args.id)
        else:
            from local_preview import make_previews
            result = make_previews(args.images, args.out_dir, args.width, args.title, args.font)
        rendered = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False)
        if getattr(args, 'out', None) and command != 'gallery':
            target = Path(args.out); target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('x', encoding='utf-8') as stream: stream.write(rendered+'\n')
        print(rendered)
        return 1 if result.get('hard_fail') or result.get('ok') is False else 0
    except (ValueError, TypeError, KeyError, OSError, sqlite3.Error, ImportError) as error:
        print(json.dumps({'ok': False, 'error': str(error)}, ensure_ascii=False))
        return 2


if __name__ == '__main__': raise SystemExit(main())
