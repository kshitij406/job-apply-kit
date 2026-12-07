#!/usr/bin/env python3
"""Read jobkit.toml and print what the kit is allowed to do.

Usage: python3 check_config.py [path/to/jobkit.toml]
Every skill runs this first and obeys the "effective" result. A feature runs only if
it is switched on in [features] AND the tier allows it.
"""
import json
import sys
import tomllib
from pathlib import Path

# Lowest tier that may use each feature.
NEEDS_TIER = {
    "find_roles": 1,
    "tailor_cv": 1,
    "track": 1,
    "sort_email": 2,
    "fill_forms": 2,
    "submit": 3,
    "create_accounts": 3,
    "email_apply": 3,
}
MAIL_LEVELS = ["none", "read", "label", "send"]
MAIL_CAP = {1: "none", 2: "label", 3: "send"}  # highest mail access each tier allows
TIER_NAMES = {1: "research", 2: "assist", 3: "autopilot"}


def load(path):
    p = Path(path)
    if not p.exists():
        sys.exit(f"No config at {p}. Run the setup skill first (/job-apply-kit:setup).")
    with p.open("rb") as f:
        return tomllib.load(f)


def effective(cfg):
    problems = []
    tier = cfg.get("tier", {}).get("level", 1)
    if tier not in TIER_NAMES:
        problems.append(f"tier.level must be 1, 2 or 3 (got {tier!r}); using 1")
        tier = 1
    feats = cfg.get("features", {})
    out = {}
    for f, need in NEEDS_TIER.items():
        on = bool(feats.get(f, False))
        if on and tier < need:
            problems.append(f"features.{f} is on but needs tier {need}+; it stays off")
        out[f] = on and tier >= need
    if out["submit"] and not out["fill_forms"]:
        problems.append("submit needs fill_forms; submit stays off")
        out["submit"] = False

    mail = cfg.get("mail", {})
    want = mail.get("access", "none")
    if want not in MAIL_LEVELS:
        problems.append(f"mail.access must be one of {MAIL_LEVELS}; using none")
        want = "none"
    cap = MAIL_CAP[tier]
    access = want if MAIL_LEVELS.index(want) <= MAIL_LEVELS.index(cap) else cap
    if access != want:
        problems.append(f"mail.access={want} is above tier {tier}'s limit; using {access}")
    if out["sort_email"] and access == "none":
        problems.append("sort_email is on but mail.access is none; sort_email stays off")
        out["sort_email"] = False
    if out["email_apply"] and access != "send":
        problems.append("email_apply needs mail.access = send; email_apply stays off")
        out["email_apply"] = False

    sites = cfg.get("sites", {})
    browser = cfg.get("browser", {})
    return {
        "tier": f"{tier} ({TIER_NAMES[tier]})",
        "features": out,
        "mail": {"access": access, "method": mail.get("method", "browser"), "address": mail.get("address", "")},
        "sites": {"blocked": sites.get("blocked", []), "allowed_only": sites.get("allowed_only", [])},
        "browser": {"cdp_port": browser.get("cdp_port", 9222), "max_tabs": browser.get("max_tabs", 10)},
        "limits": cfg.get("limits", {}),
        "models": cfg.get("models", {}),
        "problems": problems,
    }


def site_allowed(url, eff):
    """True if a URL may be visited under [sites]."""
    host = url.split("//")[-1].split("/")[0].lower()
    match = lambda d: host == d or host.endswith("." + d)
    if any(match(d.lower()) for d in eff["sites"]["blocked"]):
        return False
    only = eff["sites"]["allowed_only"]
    return not only or any(match(d.lower()) for d in only)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--site":
        eff = effective(load(args[2] if len(args) > 2 else "jobkit.toml"))
        print("allowed" if site_allowed(args[1], eff) else "blocked")
        sys.exit(0)
    print(json.dumps(effective(load(args[0] if args else "jobkit.toml")), indent=2))
