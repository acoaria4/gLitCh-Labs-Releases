"""Validate the promotion before building any code from Prototypes."""

import json
import os
from pathlib import Path
import re
import subprocess


SOURCE = "https://github.com/acoaria4/glitch-labs-prototypes.git"
MANIFEST = "studio-release.json"
# Each studio generation has its own page builder and release check in Prototypes.
STUDIOS = {
    "5": ("scripts/build-v5-pages.mjs", "scripts/check-v5-release.py"),
    "6": ("v6-c/build.mjs", "scripts/check-v6-release.py"),
}


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def validate(release, branch=""):
    if (not isinstance(release, dict) or set(release) != {"version", "source_commit"}
            or not isinstance(release["version"], str)
            or not re.fullmatch(r"[1-9][0-9]*\.(?:0|[1-9][0-9]*)", release["version"])
            or not isinstance(release["source_commit"], str)
            or not re.fullmatch(r"[0-9a-f]{40}", release["source_commit"])):
        raise ValueError(f"{MANIFEST} requires an X.Y version and full lowercase source commit SHA")

    version = release["version"]
    if version.split(".")[0] not in STUDIOS:
        raise ValueError(f"Studio {version} has no builder. Add its generation to STUDIOS in release.py")
    tag = f"refs/tags/studio-v{version}"
    if git("ls-remote", "--refs", SOURCE, tag) != f"{release['source_commit']}\t{tag}":
        raise ValueError(f"Prototypes {tag} is missing or does not match source_commit")

    # A rollback or a retry must preserve the first verified deployment tag.
    if git("ls-remote", "--refs", "origin", tag):
        # Limit fetches in Actions without making a developer's full checkout shallow.
        depth = ["--depth=1"] if os.environ.get("GITHUB_ACTIONS") == "true" else []
        git("fetch", "--quiet", *depth, "--no-tags", "origin", tag)
        if json.loads(git("show", f"FETCH_HEAD:{MANIFEST}")) != release:
            raise ValueError(f"Releases {tag} already records a different promotion")
        return True
    if branch and not re.fullmatch(re.escape(version) + r"-[a-z][A-Za-z0-9]*", branch):
        raise ValueError(f"New promotions require a {version}-camelCaseSlug branch")
    return False


def main():
    release = json.loads(Path(MANIFEST).read_text(encoding="utf-8"))
    published = validate(release, os.environ.get("GITHUB_HEAD_REF", ""))
    version, sha = release["version"], release["source_commit"]
    builder, checker = STUDIOS[version.split(".")[0]]
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
        print(f"version={version}", f"commit={sha}", f"published={str(published).lower()}",
              f"builder={builder}", f"checker={checker}", sep="\n", file=out)
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
        print(f"### Studio {version}\n\n[Approved source {sha[:12]}]({SOURCE.removesuffix('.git')}/commit/{sha})", file=out)
    public = {**release, "environment": "production"}
    (Path(os.environ["RUNNER_TEMP"]) / "version.json").write_text(
        json.dumps(public, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Release validation failed: {error}")
