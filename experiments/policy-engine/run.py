"""Run identical allow/deny cases through the Cedar CLI and `opa eval`; compare.

Stdlib only. Usage: python3 -I run.py [--repeat N] [--cedar-schema]
Needs `cedar` (cargo install cedar-policy-cli) and `opa` on PATH.
"""
import json, os, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
CEDAR = shutil.which("cedar") or os.path.expanduser("~/.cargo/bin/cedar")
OPA = shutil.which("opa")
SCHEMA = "--cedar-schema" in sys.argv  # validate each Cedar request against the schema


def build_requests():
    spec = json.load(open(os.path.join(HERE, "cases.json")))
    for c in spec["cases"]:
        ctx = {**spec["base"], **c["context"]}  # shallow merge per top-level key
        yield c, ctx


def cedar(action, ctx, tmp):
    path = os.path.join(tmp, "ctx.json")
    json.dump(ctx, open(path, "w"))
    p = subprocess.run(
        [CEDAR, "authorize", "--policies", os.path.join(HERE, "cedar", "policies.cedar"),
         "--entities", os.path.join(HERE, "cedar", "entities.json"),
         "--principal", 'Session::"s1"', "--action", f'Action::"{action}"',
         "--resource", 'Concept::"fractions.add"', "--context", path, "--verbose"]
        + (["--schema", os.path.join(HERE, "cedar", "schema.cedarschema")] if SCHEMA else []),
        capture_output=True, text=True, stdin=subprocess.DEVNULL)
    out = (p.stdout + p.stderr).strip()
    verdict = "allow" if out.startswith("ALLOW") else "deny" if out.startswith("DENY") else "error"
    if verdict == "error" and "failed to parse request" in out:
        verdict = "deny"  # schema rejected the request before evaluation: caller must deny
        out = "REJECTED " + out
    return verdict, out


def opa(action, ctx, tmp):
    path = os.path.join(tmp, "input.json")
    json.dump({**ctx, "action": action}, open(path, "w"))
    p = subprocess.run(
        [OPA, "eval", "-f", "json", "-d", os.path.join(HERE, "opa", "policy.rego"),
         "-i", path, "data.edtek.policy.decision"], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if p.returncode:
        return "error", p.stderr.strip()
    d = json.loads(p.stdout)["result"][0]["expressions"][0]["value"]
    return ("allow" if d["allow"] else "deny"), json.dumps(d, sort_keys=True)


def main():
    repeat = int(sys.argv[sys.argv.index("--repeat") + 1]) if "--repeat" in sys.argv else 1
    rows, fails = [], 0
    with tempfile.TemporaryDirectory() as tmp:
        for c, ctx in build_requests():
            outs = {"cedar": set(), "opa": set()}
            details = {}
            for _ in range(repeat):
                for name, fn in (("cedar", cedar), ("opa", opa)):
                    v, raw = fn(c["action"], ctx, tmp)
                    outs[name].add((v, raw))
                    details[name] = (v, raw)
            cv, ov = details["cedar"][0], details["opa"][0]
            stable = len(outs["cedar"]) == 1 and len(outs["opa"]) == 1
            ok = cv == c["expected"] and ov == c["expected"]
            fails += not ok
            rows.append((c["name"], c["action"], c["expected"], cv, ov, "yes" if stable else "NO", "PASS" if ok else "FAIL"))
            print(f"\n### {c['name']}\n  cedar: {details['cedar'][1]!r}\n  opa:   {details['opa'][1]}")

    print(f"\n| case | action | expected | cedar | opa | stable x{repeat} | result |")
    print("|---|---|---|---|---|---|---|")
    for r in rows:
        print("| " + " | ".join(r) + " |")
    print(f"\n{len(rows) - fails}/{len(rows)} cases where both engines match expected")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
