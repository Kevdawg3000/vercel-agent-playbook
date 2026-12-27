#!/usr/bin/env python3
"""Reduce a local Vercel text log to bounded, allowlisted troubleshooting facts."""
import argparse
import json
import re
import sys
from pathlib import Path

LIMIT_BYTES = 4 * 1024 * 1024
TOP_SIGNALS = 4
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")

# Emit only these authored IDs and hints. Never include matched text, filenames,
# paths, URLs, env values, request IDs, or arbitrary input strings in output.
RULES = (
    ("lockfile-drift", r"\bERR_PNPM_OUTDATED_LOCKFILE\b|Your lockfile needs to be updated, but yarn was run with",
     "Install", "Compare manifest and lockfile at the failing commit; reproduce the frozen install locally."),
    ("registry-access", r"\bERR_PNPM_FETCH_(?:401|403)\b|\bnpm (?:ERR!|error) code E(?:401|403)\b",
     "Install", "Verify package registry scope and credential availability without reading or printing the token."),
    ("node-engine-mismatch", r"\bEBADENGINE\b|\bERR_PNPM_UNSUPPORTED_ENGINE\b",
     "Install", "Compare the configured Node runtime with package engines and the known-good deploy."),
    ("module-not-found", r"Module not found:\s*Can't resolve|\b(?:ERR_MODULE_NOT_FOUND|MODULE_NOT_FOUND)\b",
     "Compile or runtime", "Read just the indicated line locally; check whether the missing import is installed and included for the actual root and runtime."),
    ("missing-output-directory", r"No Output Directory named .{1,220} found after the Build completed",
     "Build output", "Compare the configured output directory and framework preset with the artifacts produced by the exact build command."),
    ("type-check-error", r"\berror TS\d{4}:|\bType error:",
     "Compile", "Reproduce the failing type check at the same revision and inspect the first source location locally."),
    ("build-heap-exhaustion", r"\bJavaScript heap out of memory\b|\bReached heap limit\b",
     "Build or runtime", "Identify the process and step exhausting memory before changing limits or retrying."),
    ("function-timeout", r"\bFUNCTION_INVOCATION_TIMEOUT\b",
     "Runtime", "Inspect one matching route invocation and time its dependency calls; do not raise the duration before isolating the wait."),
    ("function-crash", r"\b(?:FUNCTION_INVOCATION_FAILED|NO_RESPONSE_FROM_FUNCTION)\b",
     "Runtime", "Inspect one matching request trace to distinguish an exception, startup failure, or missing response."),
    ("function-throttled", r"\bFUNCTION_THROTTLED\b",
     "Runtime", "Check the affected route and concurrency window before rerunning requests."),
)
RULES = tuple((ident, re.compile(pattern, re.I), phase, hint) for ident, pattern, phase, hint in RULES)
WRAPPER = re.compile(r"Command .{1,320} exited with \d+|\bELIFECYCLE\b|\bBuild failed because of webpack errors\b", re.I)


def reduce_log(data):
    if len(data) > LIMIT_BYTES:
        raise ValueError("log exceeds 4 MiB; use a smaller export for one deployment or route")
    if b"\x00" in data:
        raise ValueError("input is not a UTF-8 text log")
    try:
        content = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError("input is not a UTF-8 text log") from None
    hits = {}
    lines = content.splitlines()
    generic = None
    for n, line in enumerate(lines, 1):
        if len(line) > 16384:
            # Oversized application payloads are neither reliable log evidence
            # nor needed for these fixed signatures.
            continue
        line = ANSI.sub("", line)
        if generic is None and WRAPPER.search(line):
            generic = n
        for ident, pattern, phase, hint in RULES:
            if ident not in hits and pattern.search(line):
                hits[ident] = {
                    "id": ident, "line": n,
                    "phase_hint": phase, "next_check": hint,
                }
    found = list(hits.values())
    return {
        "schema": 1,
        "input_lines": len(lines),
        "input_bytes": len(data),
        "signals": found[:TOP_SIGNALS],
        "additional_signal_types_omitted": max(0, len(found) - TOP_SIGNALS),
        "generic_exit_first_line": generic,
        "next_step": "Verify the indicated line locally against the intended deployment and its status."
                     if found else "No known signature found. Identify build versus runtime, then inspect the first actual failure locally.",
        "limitation": "Signatures are leads, not root-cause proof. Input must be from one relevant deployment or route.",
    }


def print_json(obj):
    return json.dumps(obj, ensure_ascii=True, separators=(",", ":")) + "\n"


def demo():
    rows = [f"Install progress: fetched artifact {i} of 300 (synthetic sample)." for i in range(1, 301)]
    rows.extend([
        "ERR_PNPM_OUTDATED_LOCKFILE Cannot install with frozen-lockfile.",
        "Error: Command pnpm install exited with 1",
    ])
    return ("\n".join(rows) + "\n").encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", help="exported log path; use - for stdin")
    parser.add_argument("--demo", action="store_true", help="reduce a bundled synthetic log")
    parser.add_argument("--stats", action="store_true", help="report exact byte sizes to stderr")
    args = parser.parse_args()
    if args.demo == (args.input is not None):
        parser.error("use one input path, -, or --demo")
    try:
        if args.demo:
            raw = demo()
        elif args.input == "-":
            raw = sys.stdin.buffer.read(LIMIT_BYTES + 1)
        else:
            with Path(args.input).open("rb") as stream:
                raw = stream.read(LIMIT_BYTES + 1)
        out = print_json(reduce_log(raw))
    except OSError:
        parser.exit(2, "evidence: could not read the input log\n")
    except ValueError as err:
        parser.exit(2, f"evidence: {err}\n")
    sys.stdout.write(out)
    if args.stats:
        print(f"{len(raw)} input bytes -> {len(out.encode('utf-8'))} JSON bytes (not a token count)", file=sys.stderr)


if __name__ == "__main__":
    main()
