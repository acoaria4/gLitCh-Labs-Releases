# gLitCh Labs studio website

This repository serves [theglitchlabs.com](https://theglitchlabs.com/) through GitHub Pages from the root of `main`.

## Publish a studio update

The [v5 source and build instructions](https://github.com/acoaria4/glitch-labs-prototypes/blob/09fb72d1d9dc93d928ec8048f93d281f34d91dec/v5/README.md#rehearse-promotion-locally) live in `glitch-labs-prototypes`. From the source revision being released, run `node scripts/build-v5-pages.mjs --stage-production`. Validate the printed directory with `python scripts/check-v5-release.py --production --root <directory> --reference v1`. Copy the generated files to the root of a publishing branch in this repository, then merge the verified release into `main`. The production build contains the custom-domain file, the Google ownership file, and the 404 page.

The `scripts/` and `content/` directories in this repository belong to the pre-v5 site. Its [original documentation](https://github.com/acoaria4/gLitCh-Labs-Releases/blob/b0e57723d71e81771d4894719053e35730292c97/README.md) remains available alongside the [complete pre-v5 backup](https://github.com/acoaria4/glitch-labs-prototypes/tree/09fb72d1d9dc93d928ec8048f93d281f34d91dec/v1).
