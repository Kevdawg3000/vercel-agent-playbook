#!/usr/bin/env python3
"""Plan one Vercel evidence step from a sanitized, offline status packet."""
import argparse
import json
from pathlib import Path
import sys

DEPLOY = {"unknown", "building", "build_failed", "ready"}
RESPONSE = {"not_checked", "ok", "blocked", "not_found", "server_error", "stale"}
COSTS = {
    "none": "No cost baseline requested.",
    "builds": "Compare builds per change and install/build/upload CPU time in the same project.",
    "hosting": "Compare cache hits, response bytes, invocations and compute per successful request.",
    "inference": "Compare cost per successful task, routing attempts, tokens, latency and quality.",
    "agent": "Compare context growth and tool calls alongside the agent's reported usage.",
}
FLAGS = {"build_error", "request_log", "cache_headers", "routing_info", "protection_info", "cost_baseline"}
KEYS = {"target_verified", "deployment", "response", "cost_focus", "evidence"}
TRACKS = {
    "blocked": ("access", "protection_info", "Distinguish Vercel Deployment Protection from app authentication.",
                "Verify the intended access policy with the authorized owner; do not bypass protection."),
    "not_found": ("routing", "routing_info", "Compare route, alias target, output directory and rewrites.",
                  "Reproduce the affected route locally using the deployed configuration."),
    "server_error": ("runtime", "request_log", "Find one matching request by deployment, route, status and UTC time.",
                     "Isolate the failing dependency or code path with an existing trace or local stub."),
    "stale": ("cache", "cache_headers", "Compare sanitized cache headers and origin/source data.",
              "Test the suspected cache layer and scope locally before proposing invalidation."),
}


def validated(packet):
    if type(packet) is not dict or set(packet) != KEYS:
        raise ValueError("packet must contain exactly the documented five fields")
    if type(packet["target_verified"]) is not bool:
        raise ValueError("target_verified must be a boolean")
    for key, options in (("deployment", DEPLOY), ("response", RESPONSE), ("cost_focus", COSTS)):
        if type(packet[key]) is not str or packet[key] not in options:
            raise ValueError(f"unsupported {key}")
    evidence = packet["evidence"]
    if type(evidence) is not list or any(type(x) is not str or x not in FLAGS for x in evidence):
        raise ValueError("evidence must be a list of documented flags")
    if len(set(evidence)) != len(evidence):
        raise ValueError("duplicate evidence flag")
    return packet


def plan(packet):
    p = validated(packet)
    state, response, flags = p["deployment"], p["response"], set(p["evidence"])
    if not p["target_verified"]:
        lane, step = "target", "Verify team, project, environment and immutable deployment."
    elif state == "unknown":
        lane, step = "deployment", "Inspect exact deployment state before changing anything."
    elif state != "ready" and response != "not_checked":
        lane, step = "conflict", "Confirm the build and response came from the same immutable deployment."
    elif state == "building":
        lane, step = "wait", "Check the existing build state; don't create a second deployment."
    elif state == "build_failed":
        lane = "build"
        step = ("Reproduce the first known error with the same root, lockfile, runtime and build command."
                if "build_error" in flags else "Read the first actionable error in existing build logs.")
    elif response in TRACKS:
        lane, flag, collect, diagnose = TRACKS[response]
        step = diagnose if flag in flags else collect
    elif response == "not_checked":
        lane, step = "verify", "Use an authorized, non-mutating route or local smoke check."
    elif p["cost_focus"] != "none":
        lane = "cost"
        step = ("Propose one measurable experiment against the recorded baseline."
                if "cost_baseline" in flags else "Collect the baseline from existing authorized telemetry.")
    else:
        lane, step = "done", "Record what was verified; do not infer that other routes are healthy."
    return {
        "lane": lane,
        "next_step": step,
        "cost_metric": COSTS[p["cost_focus"]],
        "redeploy_recommended": False,
        "writes_performed": False,
        "scope": "Offline recommendation only. Verify scope and authorization before probes or mutations.",
    }


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    args = parser.parse_args(argv)
    try:
        with args.packet.open("rb") as file:
            data = file.read(16385)
        if len(data) > 16384:
            raise ValueError("packet exceeds 16 KiB")
        result = plan(json.loads(data, object_pairs_hook=unique))
    except (OSError, ValueError, RecursionError):
        print("Invalid packet: submit only the five documented fields and supported flags.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
