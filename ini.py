#!/usr/bin/env python3
"""ini - INI/TOML-lite config file toolkit.

Parse, query, set, diff, and convert INI files. Zero dependencies.
"""

import argparse
import json
import os
import re
import sys
from collections import OrderedDict


def parse_ini(path):
    sections = OrderedDict()
    current = "__global__"
    sections[current] = OrderedDict()
    with open(path) as f:
        for line in f:
            line = line.rstrip("\n")
            stripped = line.strip()
            if not stripped or stripped.startswith(("#", ";")):
                continue
            m = re.match(r'^\[(.+)\]$', stripped)
            if m:
                current = m.group(1).strip()
                if current not in sections:
                    sections[current] = OrderedDict()
                continue
            m = re.match(r'^([^=]+?)\s*=\s*(.*)', line)
            if m:
                key = m.group(1).strip()
                val = m.group(2).strip().strip('"').strip("'")
                sections[current][key] = val
    if not sections["__global__"]:
        del sections["__global__"]
    return sections


def write_ini(sections, path):
    with open(path, "w") as f:
        for sec, kvs in sections.items():
            if sec != "__global__":
                f.write(f"\n[{sec}]\n")
            for k, v in kvs.items():
                f.write(f"{k} = {v}\n")


def cmd_parse(args):
    sections = parse_ini(args.file)
    if args.json:
        print(json.dumps(sections, indent=2))
    else:
        for sec, kvs in sections.items():
            if sec != "__global__":
                print(f"[{sec}]")
            for k, v in kvs.items():
                print(f"  {k} = {v}")
            print()


def cmd_get(args):
    sections = parse_ini(args.file)
    if "." in args.key:
        sec, key = args.key.split(".", 1)
    else:
        sec, key = "__global__", args.key
    val = sections.get(sec, {}).get(key)
    if val is not None:
        print(val)
    else:
        if args.default is not None:
            print(args.default)
        else:
            print(f"Key not found: {args.key}", file=sys.stderr)
            sys.exit(1)


def cmd_set(args):
    sections = parse_ini(args.file)
    if "." in args.key:
        sec, key = args.key.split(".", 1)
    else:
        sec, key = "__global__", args.key
    if sec not in sections:
        sections[sec] = OrderedDict()
    sections[sec][key] = args.value
    write_ini(sections, args.file)
    print(f"Set {args.key} = {args.value}")


def cmd_del(args):
    sections = parse_ini(args.file)
    if "." in args.key:
        sec, key = args.key.split(".", 1)
    else:
        sec, key = "__global__", args.key
    if sec in sections and key in sections[sec]:
        del sections[sec][key]
        write_ini(sections, args.file)
        print(f"Deleted: {args.key}")
    else:
        print(f"Not found: {args.key}", file=sys.stderr)
        sys.exit(1)


def cmd_diff(args):
    a = parse_ini(args.file1)
    b = parse_ini(args.file2)
    all_secs = sorted(set(list(a.keys()) + list(b.keys())))
    changes = 0
    for sec in all_secs:
        sa = a.get(sec, {})
        sb = b.get(sec, {})
        all_keys = sorted(set(list(sa.keys()) + list(sb.keys())))
        for k in all_keys:
            va, vb = sa.get(k), sb.get(k)
            prefix = f"{sec}.{k}" if sec != "__global__" else k
            if va is None:
                print(f"  + {prefix} = {vb}")
                changes += 1
            elif vb is None:
                print(f"  - {prefix} = {va}")
                changes += 1
            elif va != vb:
                print(f"  ~ {prefix}: {va!r} → {vb!r}")
                changes += 1
    print(f"\n{changes} differences", file=sys.stderr)


def cmd_to_json(args):
    sections = parse_ini(args.file)
    print(json.dumps(sections, indent=2))


def cmd_from_json(args):
    data = json.load(open(args.file))
    out = args.output or args.file.rsplit(".", 1)[0] + ".ini"
    sections = OrderedDict()
    for sec, kvs in data.items():
        sections[sec] = OrderedDict()
        for k, v in kvs.items():
            sections[sec][k] = str(v)
    write_ini(sections, out)
    print(f"Written: {out}")


def cmd_sections(args):
    sections = parse_ini(args.file)
    for sec in sections:
        count = len(sections[sec])
        print(f"  {sec}: {count} keys")


def main():
    p = argparse.ArgumentParser(description="INI config file toolkit")
    sub = p.add_subparsers(dest="cmd")

    pp = sub.add_parser("parse", help="Parse and display")
    pp.add_argument("file"); pp.add_argument("--json", action="store_true")

    gp = sub.add_parser("get", help="Get a value")
    gp.add_argument("file"); gp.add_argument("key")
    gp.add_argument("-d", "--default")

    sp = sub.add_parser("set", help="Set a value")
    sp.add_argument("file"); sp.add_argument("key"); sp.add_argument("value")

    dp = sub.add_parser("del", help="Delete a key")
    dp.add_argument("file"); dp.add_argument("key")

    dfp = sub.add_parser("diff", help="Diff two INI files")
    dfp.add_argument("file1"); dfp.add_argument("file2")

    sub.add_parser("to-json", help="Convert to JSON").add_argument("file")

    fjp = sub.add_parser("from-json", help="Convert from JSON")
    fjp.add_argument("file"); fjp.add_argument("-o", "--output")

    sub.add_parser("sections", help="List sections").add_argument("file")

    args = p.parse_args()
    if not args.cmd:
        p.print_help()
        sys.exit(1)
    {"parse": cmd_parse, "get": cmd_get, "set": cmd_set, "del": cmd_del,
     "diff": cmd_diff, "to-json": cmd_to_json, "from-json": cmd_from_json,
     "sections": cmd_sections}[args.cmd](args)


if __name__ == "__main__":
    main()
