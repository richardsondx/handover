"""Run an approved, local web scenario in an isolated browser."""
import argparse
import hashlib
import json
import time
from pathlib import Path
from urllib.parse import urlsplit


def origin(url):
    u = urlsplit(url)
    if u.scheme != "http" or u.hostname != "127.0.0.1" or u.username is not None:
        raise ValueError("Only HTTP on 127.0.0.1 is supported")
    return u.port or 80


def validate(plan):
    origin(plan["url"])
    checks = 0
    for step in plan["steps"]:
        keys = set(step)
        if keys in ({"click"}, {"press"}, {"fill", "value"}):
            checks = 0
        elif keys == {"visible", "expected"} and type(step["expected"]) is bool:
            checks += 1
        elif keys == {"text", "expected"} and isinstance(step["expected"], str):
            checks += 1
        else:
            raise ValueError(f"Invalid scenario step {keys}")
    if not checks:
        raise ValueError("End with an explicit check")


def perform(page, step, result):
    if "click" in step:
        page.locator(step["click"]).click()
    elif "press" in step:
        page.keyboard.press(step["press"])
    elif "fill" in step:
        page.locator(step["fill"]).fill(step["value"])
    else:
        kind = "visible" if "visible" in step else "text"
        target = page.locator(step[kind])
        # Missing or ambiguous selectors must never count as hidden.
        target.wait_for(state="attached")
        expected = step["expected"]
        result["expected"] = expected
        if kind == "visible":
            result["actual"] = target.is_visible()
            target.wait_for(state="visible" if expected else "hidden")
            target.wait_for(state="attached")
            result["actual"] = target.is_visible()
        else:
            result["actual"] = target.inner_text()
            from playwright.sync_api import expect
            expect(target).to_have_text(expected, use_inner_text=True, timeout=3000)
            result["actual"] = target.inner_text()
        if result["actual"] != expected:
            raise ValueError("Observed state differs from expectation")


def inspect(browser, plan, out, report, video):
    port = origin(plan["url"])
    ctx = browser.new_context(viewport=plan.get("viewport", {"width": 1280, "height": 800}),
                              service_workers="block", accept_downloads=False,
                              record_video_dir=out if video else None)
    issues = report["issues"]
    def route(request_route):
        try:
            if origin(request_route.request.url) == port:
                return request_route.continue_()
        except ValueError:
            pass
        issues.append("out-of-scope request blocked")
        request_route.abort()

    try:
        ctx.route("**/*", route)
        ctx.route_web_socket("**/*", lambda ws: (issues.append("WebSocket blocked"), ws.close()))
        ctx.on("response", lambda r: issues.append(f"HTTP {r.status}") if r.status >= 400 else None)
        ctx.on("requestfailed", lambda r: issues.append("request failed"))
        page = ctx.new_page()
        page.set_default_timeout(3000)
        page.on("pageerror", lambda e: issues.append("page exception"))
        page.on("console", lambda m: issues.append("console error") if m.type == "error" else None)
        page.goto(plan["url"], wait_until="load", timeout=15000)
        page.screenshot(path=out / "00.png")
        if video:
            time.sleep(0.8)  # Hold each frame for human review.
        for i, step in enumerate(plan["steps"], 1):
            result = {"step": i, "passed": False, "image": f"{i:02}.png"}
            report["observations"].append(result)
            try:
                perform(page, step, result)
                result["passed"] = True
            finally:
                page.screenshot(path=out / result["image"])
                if video:
                    time.sleep(0.8)
        if origin(page.url) != port:
            raise ValueError("Unexpected final origin")
    finally:
        ctx.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["doctor", "inspect", "replay", "evidence"])
    parser.add_argument("source", nargs="?", type=Path, help="scenario JSON or prior evidence directory")
    parser.add_argument("--out", type=Path, help="new evidence directory")
    parser.add_argument("--video", action="store_true", help="record a local WebM")
    parser.add_argument("--channel", choices=["chrome", "chromium"], default="chrome")
    args = parser.parse_args()
    if args.command != "doctor" and not args.source:
        parser.error("source required")
    if args.command in ("replay", "evidence"):
        prior = json.loads((args.source / "report.json").read_text())
        raw = (args.source / "scenario.json").read_bytes()
        if hashlib.sha256(raw).hexdigest() != prior["scenario_sha256"]:
            parser.error("scenario changed since capture")
        if args.command == "evidence":
            print(json.dumps(prior, indent=2))
            return
    elif args.command == "inspect":
        raw = args.source.read_bytes()
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=args.channel)
        try:
            if args.command == "doctor":
                print(json.dumps({"browser": browser.version}))
                return
            if not args.out:
                parser.error("--out required")
            plan = json.loads(raw)
            validate(plan)
            args.out.mkdir(mode=0o700)
            (args.out / "scenario.json").write_bytes(raw)
            report = dict(scenario_sha256=hashlib.sha256(raw).hexdigest(), browser=browser.version,
                          observations=[], issues=[], passed=False)
            try:
                inspect(browser, plan, args.out, report, args.video)
                report["passed"] = not report["issues"]
            except Exception as error:
                report["issues"].append(type(error).__name__)
            (args.out / "report.json").write_text(json.dumps(report, indent=2))
            print(json.dumps(report))
            return 0 if report["passed"] else 1
        finally:
            browser.close()


if __name__ == "__main__":
    raise SystemExit(main())
