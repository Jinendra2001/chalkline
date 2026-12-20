#!/usr/bin/env python3
"""cost_model.py: monthly model-cost estimate with a sanity check and a sensitivity table (Chalkline).

Standard library only. No network access and no built-in prices: prices change, so look them up,
log each source as an E- entry, and pass the prices in together with those evidence IDs.

  python cost_model.py --requests-per-day 2000 --input-tokens 1500 --output-tokens 350 \
      --route "small:0.8:0.10:0.50" --route "large:0.2:2.00:10.00" --evidence E-009 \
      [--days 30] [--calls-per-request 1] [--users 20000] [--cache-share 0.5] [--record]

--route NAME:SHARE:INPUT_PRICE:OUTPUT_PRICE[:CACHE_READ_PRICE]
        SHARE is the fraction of requests (0..1, all routes sum to 1); prices are USD per million
        tokens. One model: --route "main:1:2.00:10.00".
--cache-share S   fraction of input tokens served from a prompt cache (only for routes that give a
                  cache-read price; cache writes are not modelled)
--evidence IDS    comma-separated evidence IDs for the prices (required unless --allow-unsourced)
--record          append the result as a V- entry to the evidence log (uses evidence_log.py)
"""
import argparse
import shlex
import sys
from pathlib import Path

__version__ = "2.1.0"


def parse_route(spec):
    parts = spec.split(":")
    if len(parts) not in (4, 5):
        raise SystemExit("--route must be NAME:SHARE:INPUT_PRICE:OUTPUT_PRICE[:CACHE_READ_PRICE], got %r" % spec)
    try:
        nums = [float(x) for x in parts[1:]]
    except ValueError:
        raise SystemExit("--route %r: share and prices must be numbers" % spec)
    if not 0 < nums[0] <= 1 or any(x < 0 for x in nums[1:]):
        raise SystemExit("--route %r: share must be in (0, 1] and prices must be >= 0" % spec)
    return {"name": parts[0], "share": nums[0], "in": nums[1], "out": nums[2], "cache": nums[3] if len(nums) == 4 else None}


def cost(routes, requests, in_tok, out_tok, cache_share):
    rows, total = [], 0.0
    for r in routes:
        req = requests * r["share"]
        tin, tout = req * in_tok, req * out_tok
        cached = tin * cache_share if r["cache"] is not None else 0.0
        c = (tin - cached) / 1e6 * r["in"] + cached / 1e6 * (r["cache"] or 0.0) + tout / 1e6 * r["out"]
        rows.append((r, req, tin, tout, c))
        total += c
    return rows, total


def per_request_cost(routes, in_tok, out_tok, cache_share):
    """Second method: cost of one average request, built bottom-up from per-token prices."""
    one = 0.0
    for r in routes:
        cached = in_tok * cache_share if r["cache"] is not None else 0.0
        one += r["share"] * ((in_tok - cached) * r["in"] + cached * (r["cache"] or 0.0) + out_tok * r["out"]) / 1e6
    return one


def input_warnings(routes, in_tok, out_tok, cache_share):
    """Inputs that usually mean a unit or typing mistake. Warnings, not errors: check them."""
    w = []
    for r in routes:
        for label, price in (("input", r["in"]), ("output", r["out"])):
            if price and not 0.01 <= price <= 200:
                w.append("%s %s price %s USD/MTok is outside 0.01-200: is it per 1K tokens, or per token?" % (r["name"], label, price))
        if r["out"] and r["in"] and r["out"] < r["in"]:
            w.append("%s output price is below its input price; LLM output tokens usually cost more" % r["name"])
        if r["cache"] is not None and r["in"] and r["cache"] >= r["in"]:
            w.append("%s cache-read price is not below its input price" % r["name"])
    if in_tok > 1000000 or out_tok > 200000:
        w.append("token counts per call look implausibly large (%s in, %s out)" % (in_tok, out_tok))
    if out_tok == 0:
        w.append("output tokens are 0")
    if cache_share and all(r["cache"] is None for r in routes):
        w.append("--cache-share is set but no route gives a cache-read price, so it has no effect")
    return w


def money(x):
    return "$%s" % ("{:,.2f}".format(x) if x >= 1 else "{:.4f}".format(x))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", action="version", version="%(prog)s " + __version__)
    vol = ap.add_mutually_exclusive_group(required=True)
    vol.add_argument("--requests-per-day", type=float)
    vol.add_argument("--monthly-requests", type=float)
    ap.add_argument("--days", type=float, default=30.0, help="days per month (default 30)")
    ap.add_argument("--calls-per-request", type=float, default=1.0, help="model calls per user request (default 1)")
    ap.add_argument("--input-tokens", type=float, required=True, help="average input tokens per call")
    ap.add_argument("--output-tokens", type=float, required=True, help="average output tokens per call")
    ap.add_argument("--route", action="append", required=True, help="NAME:SHARE:INPUT_PRICE:OUTPUT_PRICE[:CACHE_READ_PRICE]")
    ap.add_argument("--cache-share", type=float, default=0.0)
    ap.add_argument("--users", type=float, help="monthly active users, for cost per user")
    ap.add_argument("--evidence", help="evidence IDs for the prices, e.g. E-009,E-010")
    ap.add_argument("--allow-unsourced", action="store_true", help="run without evidence IDs (result is marked unusable for decisions)")
    ap.add_argument("--record", action="store_true", help="append the result as a V- entry to the evidence log")
    ap.add_argument("--docs", default="docs")
    ap.add_argument("--log", help="evidence log file for --record (default <docs>/15-evidence-and-validation-log.md)")
    args = ap.parse_args(argv)

    if not args.evidence and not args.allow_unsourced:
        raise SystemExit("Prices need sources: log them as E- entries and pass --evidence E-nnn (or --allow-unsourced for a rough sketch).")
    if args.record and not args.evidence:
        raise SystemExit("--record needs --evidence: unsourced prices must not enter the evidence log as an analysis.")
    if not 0 <= args.cache_share <= 1:
        raise SystemExit("--cache-share must be between 0 and 1")
    routes = [parse_route(s) for s in args.route]
    share = sum(r["share"] for r in routes)
    if abs(share - 1.0) > 1e-6:
        raise SystemExit("route shares sum to %.4f; they must sum to 1" % share)
    base_requests = args.monthly_requests if args.monthly_requests is not None else args.requests_per_day * args.days
    calls = base_requests * args.calls_per_request

    rows, total = cost(routes, calls, args.input_tokens, args.output_tokens, args.cache_share)
    second = per_request_cost(routes, args.input_tokens, args.output_tokens, args.cache_share) * calls
    agree = abs(second - total) <= max(1e-9, 1e-9 * total)
    # Bounds: a mix of routes cannot cost less than all-cheapest or more than all-priciest.
    singles = [cost([dict(r, share=1.0)], calls, args.input_tokens, args.output_tokens, args.cache_share)[1] for r in routes]
    in_bounds = min(singles) - 1e-9 <= total <= max(singles) + 1e-9
    warnings = input_warnings(routes, args.input_tokens, args.output_tokens, args.cache_share)

    print("## Monthly model cost estimate")
    if args.allow_unsourced and not args.evidence:
        print("\n**Warning: prices are unsourced. Do not use this result for decisions.**")
    print("\n| Route | Share | Calls / month | Input tokens | Output tokens | Cost / month |")
    print("|---|---|---|---|---|---|")
    for r, req, tin, tout, c in rows:
        print("| %s | %.0f%% | %s | %s | %s | %s |" % (r["name"], 100 * r["share"], "{:,.0f}".format(req),
                                                   "{:,.0f}".format(tin), "{:,.0f}".format(tout), money(c)))
    print("| **Total** | 100%% | %s | | | **%s** |" % ("{:,.0f}".format(calls), money(total)))
    per_req = total / base_requests if base_requests else 0.0
    print("\nPer user request: %s · per 1,000 requests: %s%s" % (
        money(per_req), money(per_req * 1000), (" · per user: %s" % money(total / args.users)) if args.users else ""))
    print("Sanity check: per-request cost x volume = %s (%s); total within the all-cheapest to all-priciest range %s to %s (%s)." % (
        money(second), "matches" if agree else "DOES NOT MATCH", money(min(singles)), money(max(singles)), "yes" if in_bounds else "NO"))
    for w in warnings:
        print("Check this input: %s." % w)

    print("\n### Sensitivity")
    print("| Scenario | Cost / month |")
    print("|---|---|")
    scen = [("volume x0.5", 0.5, 1, 1), ("volume x2", 2, 1, 1), ("prices x0.5", 1, 0.5, 1), ("prices x2", 1, 2, 1),
            ("output tokens x2", 1, 1, 2)]
    sens = []
    for label, vf, pf, of in scen:
        scaled = [dict(r, **{"in": r["in"] * pf, "out": r["out"] * pf, "cache": None if r["cache"] is None else r["cache"] * pf}) for r in routes]
        _, c = cost(scaled, calls * vf, args.input_tokens, args.output_tokens * of, args.cache_share)
        sens.append((label, c))
        print("| %s | %s |" % (label, money(c)))
    print("\nNot modelled: retries, agent loops, tool calls, cache writes, batch discounts, tiered or long-context pricing. Add them before relying on the number.")

    if args.record:
        here = Path(__file__).resolve().parent
        sys.path.insert(0, str(here))
        import evidence_log  # same folder
        cmd = "python %s %s" % (sys.argv[0] if argv is None else "cost_model.py",
                                " ".join(shlex.quote(a) for a in (argv if argv is not None else sys.argv[1:]) if a != "--record"))
        try:
            log = evidence_log.evidence_write_path(argparse.Namespace(log=args.log, docs=args.docs))
            new_id = evidence_log.append_entry(log, "V", [
            "what was computed=Monthly model cost (%s)" % ", ".join(r["name"] for r in routes),
            "inputs (with ids)=%s calls/month (%s requests x %s calls); %s in / %s out tokens; routes %s; cache share %s; prices from %s" % (
                "{:,.0f}".format(calls), "{:,.0f}".format(base_requests), args.calls_per_request, "{:,.0f}".format(args.input_tokens),
                "{:,.0f}".format(args.output_tokens), "; ".join("%s %.0f%% at %s/%s per MTok" % (r["name"], 100 * r["share"], r["in"], r["out"]) for r in routes),
                args.cache_share, args.evidence),
            "method / formula=sum over routes of calls x share x (uncached input x input price + cached input x cache price + output x output price) / 1e6",
            "result=%s per month; %s per request" % (money(total), money(per_req)),
            "assumptions=Average token counts; no retries, agent loops, cache writes or tiered pricing",
            "reproduce=%s" % cmd,
            "sanity check=per-request x volume %s; within route bounds %s-%s: %s; input warnings: %s" % (
                "matches" if agree else "does not match", money(min(singles)), money(max(singles)), "yes" if in_bounds else "no",
                "; ".join(warnings) if warnings else "none"),
            "sensitivity=%s" % "; ".join("%s %s" % (l, money(c)) for l, c in sens),
            ], evidence_log.datetime.date.today().isoformat())
        except evidence_log.LogError as e:
            print("error: could not record the analysis: %s" % e, file=sys.stderr)
            return e.code
        print("\nRecorded as %s in %s." % (new_id, log))
    return 0 if (agree and in_bounds) else 1


if __name__ == "__main__":
    sys.exit(main())
