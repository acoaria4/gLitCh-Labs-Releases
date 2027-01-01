# gLitCh Labs studio website

[The live version](https://theglitchlabs.com/version.json) identifies the studio version and exact source commit currently served by [theglitchlabs.com](https://theglitchlabs.com/). The [Prototypes repository](https://github.com/acoaria4/glitch-labs-prototypes) owns the numbering and editable site. The shared baseline is `5.0`.

## Promote a tested revision

1. Test and merge the versioned branch in Prototypes. Keep the branch available. Its exact tip must be part of Prototypes `main`.
2. From the sibling Prototypes checkout, run `python scripts/promote-studio.py 5.1-homepagePolish` with the approved branch name. Check the printed SHA and repeat with `--apply` to create the source tag and a draft PR in this repository. Skipped versions are fine.
3. Review the matching branch, the `version` and full `source_commit` in `studio-release.json`, and the **Build and check the pinned studio** result. The [Studio promotion workflow](https://github.com/acoaria4/gLitCh-Labs-Releases/actions/workflows/studio-promotion.yml) checks the Prototypes tag, builds the pinned commit with its generation's own builder (v5 for `5.x`, v6-c for `6.x`), adds historical assets and generates `version.json`. The PR run includes the checked Pages artifact for review.
4. Merge the approved PR. The workflow rebuilds from the same commit, deploys and compares every public file, both invitation formats and the branded 404 to the checked artifact. Once verification passes, Releases creates its own `studio-vX.Y` tag at the deployment commit. The two tags refer to different repositories and share the same version.

For a rehearsal, run the workflow manually with **Deploy the current main release after validation** unchecked. To retry a production deployment, run it from the latest `main` with that option checked. A retry of an already verified version preserves its original tag.

## Roll back

Restore the entire manifest from the previous verified tag on a rollback branch, for example `git restore --source=studio-v5.0 -- studio-release.json`. Review and merge that PR after the build passes. Check live verification and the public version again. Never retag an existing version or revert the versioning workflow to recover an older site.

## Historical URLs

The files at the repository root record the v5 launch. The workflow stages a fresh site from the pinned revision on each release. It also supplies the older image, font, stylesheet and script URLs recorded in `scripts/promotion/legacy-assets.txt` from this repository when the new site does not already supply them. The [complete pre-v5 studio backup](https://github.com/acoaria4/glitch-labs-prototypes/tree/09fb72d1d9dc93d928ec8048f93d281f34d91dec/v1) is available separately.
