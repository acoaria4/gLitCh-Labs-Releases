"""Verify the deployed studio against the exact artifact uploaded to GitHub Pages."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from http.client import HTTPException
from pathlib import Path
import sys
import time
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import HTTPRedirectHandler, Request, build_opener


ORIGIN = "https://theglitchlabs.com"
INVITE = "expenses/invite.html"


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def checks(stage):
    for required in ("index.html", "404.html", "version.json", INVITE):
        if not (stage / required).is_file():
            raise ValueError(f"Missing {required} in staged site {stage}")

    items = []
    for file in sorted(stage.rglob("*")):
        if file.is_file():
            path = file.relative_to(stage).as_posix()
            route = path.removesuffix("index.html") if file.name == "index.html" else path
            items.append(("/" + quote(route), file, 200))
    for key in ("t", "token"):
        items.append((f"/{INVITE}?{key}=studio-release-check", stage / INVITE, 200))
    items.append(("/studio-release-check/nonexistent-page", stage / "404.html", 404))
    return items


def compare(item, origin=ORIGIN):
    route, file, status = item
    request = Request(origin + route, headers={
        "User-Agent": "gLitCh-Labs-release-verifier",
        "Accept-Encoding": "identity",
        "Cache-Control": "no-cache",
    })
    try:
        try:
            response = build_opener(NoRedirects).open(request, timeout=15)
        except HTTPError as error:
            response = error  # The branded 404 must be checked like any other body.
        with response:
            if response.status != status:
                location = response.headers.get("Location")
                detail = f" to {location}" if location else ""
                return f"HTTP {response.status}{detail}, expected {status}"
            expected = file.read_bytes()
            actual = response.read(len(expected) + 1)
            if actual != expected:
                if len(actual) > len(expected):
                    return f"response is longer than the staged {len(expected)} bytes"
                return (f"content differs, received {len(actual)} bytes "
                        f"({sha256(actual).hexdigest()[:12]}), expected {len(expected)} "
                        f"({sha256(expected).hexdigest()[:12]})")
    except (OSError, HTTPException) as error:
        return str(error)
    return None


def verify(stage):
    items = checks(stage)
    pending = items
    for attempt, delay in enumerate((0, 5, 10, 20, 40, 60), 1):
        time.sleep(delay)
        with ThreadPoolExecutor(max_workers=6) as pool:
            failures = [(item, message) for item, message in zip(pending, pool.map(compare, pending))
                        if message is not None]
        print(f"Attempt {attempt}: {len(items) - len(failures)}/{len(items)} verified", flush=True)
        if not failures:
            print(f"Verified {len(items) - 3} files, both invitation links and the nested 404.")
            return True
        for (route, _, _), message in failures[:8]:
            print(f"  {route}: {message}", flush=True)
        pending = [item for item, _ in failures]
    print("Verification failed:", file=sys.stderr)
    for (route, _, _), message in failures:
        print(f"  {route}: {message}", file=sys.stderr)
    return False


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", type=Path, help="directory uploaded to Pages")
    try:
        sys.exit(0 if verify(parser.parse_args().stage.resolve()) else 1)
    except (ValueError, OSError) as error:
        sys.exit(str(error))
