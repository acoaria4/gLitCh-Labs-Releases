# Studio promotions

- The source of studio versions is `acoaria4/glitch-labs-prototypes`. Starting at `5.0`, use the tested Prototypes branch name and version unchanged for each promotion. Do not increment the Releases version independently. Skipping prototype versions is expected.
- Use `scripts/promote-studio.py` from the Prototypes checkout to open the draft PR. For normal promotions, only `studio-release.json` changes here. Its version must match the Prototypes `studio-vX.Y` tag at the pinned source commit.
- Review the build and obtain approval before merging. Check the public verification job, matching release tag and `https://theglitchlabs.com/version.json` after deployment.
- Keep all studio tags when deleting old branches. To roll back, restore the manifest from a verified release tag and follow the same review and verification process. Never move an existing tag.

# Commits and pull requests

- Do not credit Claude or any other AI tool, here or in Prototypes. Leave out "Co-Authored-By" lines for it in commits and "Generated with" lines in pull requests, even when a tool's default asks for them.
