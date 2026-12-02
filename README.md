# gLitCh Labs studio website

This repository publishes [theglitchlabs.com](https://theglitchlabs.com/). The [prototypes repository](https://github.com/acoaria4/glitch-labs-prototypes) holds the editable site, its build scripts, and the tester preview. The commit in `studio-release.json` selects the production version.

## Promote a tested revision

1. Test the revision in the prototypes repository and copy its full 40-character commit SHA.
2. Open a pull request against `main` in this repository. Change the `source_commit` value in `studio-release.json` to that SHA. Include a link to the source changes and what testers should check.
3. Review the **Build and check the pinned studio** result. It generates the production site, checks the public routes, store destinations, policy pages, ownership files and invite handler, and packages the site for Pages. The PR run makes its `github-pages` artifact available for inspection.
4. Merge the approved PR. The [Studio promotion workflow](https://github.com/acoaria4/gLitCh-Labs-Releases/actions/workflows/studio-promotion.yml) builds from the same source commit, deploys the checked artifact, and compares every published file to the live custom domain. It also requests both Expenses invitation URL formats and a missing page to verify the branded 404. A release is complete when **Verify the public domain** passes.

For a rehearsal, run the workflow manually with **Deploy the current main release after validation** unchecked. To retry a production deployment, run it from the latest `main` with that option checked.

## Roll back

Revert the promotion PR, or open a PR restoring the previous working `source_commit`. Merge after its build passes and check the live verification result. The selected commit and its deployment history are visible in GitHub.

## Historical URLs

The files at the repository root record the v5 launch. The workflow stages a fresh site from the pinned revision on each release. It also supplies the older image, font, stylesheet and script URLs recorded in `scripts/promotion/legacy-assets.txt` from this repository when the new site does not already supply them. The [complete pre-v5 studio backup](https://github.com/acoaria4/glitch-labs-prototypes/tree/09fb72d1d9dc93d928ec8048f93d281f34d91dec/v1) is available separately.
