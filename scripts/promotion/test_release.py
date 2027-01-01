"""Offline release identity, retry and rollback checks."""

import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import release


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.pin = {"version": "5.3", "source_commit": "a" * 40}
        self.source = "a" * 40 + "\trefs/tags/studio-v5.3"
        self.git = self.enterContext(patch.object(release, "git"))

    def test_schema(self):
        for bad in ({"source_commit": "a" * 40}, dict(self.pin, version="5.03"),
                    dict(self.pin, source_commit="a" * 7), dict(self.pin, extra=True)):
            with self.assertRaises(ValueError):
                release.validate(bad)
        self.git.assert_not_called()

    def test_unknown_generation_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "no builder"):
            release.validate(dict(self.pin, version="7.0"))
        self.git.assert_not_called()

    def test_each_generation_uses_its_own_builder(self):
        for version, expected in (("5.1", "builder=scripts/build-v5-pages.mjs\nchecker=scripts/check-v5-release.py\n"),
                                  ("6.5", "builder=v6-c/build.mjs\nchecker=scripts/check-v6-release.py\n")):
            pin = dict(self.pin, version=version)
            self.git.side_effect = [self.source.replace("5.3", version), ""]
            with self.subTest(version), TemporaryDirectory() as tmp:
                folder = Path(tmp)
                manifest = folder / "studio-release.json"
                manifest.write_text(json.dumps(pin), encoding="utf-8")
                with patch.object(release, "MANIFEST", str(manifest)), patch.dict(
                    os.environ, GITHUB_HEAD_REF=f"{version}-someChange", RUNNER_TEMP=tmp,
                    GITHUB_OUTPUT=str(folder / "output"), GITHUB_STEP_SUMMARY=str(folder / "summary")
                ):
                    release.main()
                self.assertTrue((folder / "output").read_text(encoding="utf-8").endswith(expected))

    def test_source_tag_is_required_and_pinned(self):
        for tag in ("", self.source.replace("a" * 40, "b" * 40)):
            self.git.return_value = tag
            with self.assertRaisesRegex(ValueError, "Prototypes"):
                release.validate(self.pin)

    def test_new_promotion_requires_matching_branch(self):
        self.git.side_effect = [self.source, ""]
        with self.assertRaisesRegex(ValueError, "branch"):
            release.validate(self.pin, "5.2-someChange")

    def test_rollback_preserves_verified_tag(self):
        self.git.side_effect = [self.source, "existing", "", json.dumps(self.pin)]
        self.assertTrue(release.validate(self.pin, "rollback"))

    def test_version_cannot_be_reassigned(self):
        self.git.side_effect = [self.source, "existing", "", json.dumps(dict(self.pin, source_commit="b" * 40))]
        with self.assertRaisesRegex(ValueError, "different promotion"):
            release.validate(self.pin)

    def test_public_identity(self):
        self.git.side_effect = [self.source, ""]
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            manifest = folder / "studio-release.json"
            manifest.write_text(json.dumps(self.pin), encoding="utf-8")
            with patch.object(release, "MANIFEST", str(manifest)), patch.dict(
                os.environ, GITHUB_HEAD_REF="5.3-productMotion", RUNNER_TEMP=tmp,
                GITHUB_OUTPUT=str(folder / "output"), GITHUB_STEP_SUMMARY=str(folder / "summary")
            ):
                release.main()
            public = json.loads((folder / "version.json").read_text(encoding="utf-8"))
            self.assertEqual(public, dict(self.pin, environment="production"))
            self.assertIn("published=false", (folder / "output").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
