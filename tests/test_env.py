import tempfile
import unittest
from pathlib import Path

from src.common import env
from src.common.env import DriveRootNotFound, OVERRIDE_VAR, PROJECT_FOLDER


class ResolveRootTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def make(self, name):
        path = self.base / name / PROJECT_FOLDER
        path.mkdir(parents=True)
        return path

    def test_first_existing_candidate_wins(self):
        second = self.make("second")
        third = self.make("third")
        candidates = [self.base / "first" / PROJECT_FOLDER, second, third]
        self.assertEqual(env.resolve_project_root(candidates), second)

    def test_override_wins_over_candidates(self):
        candidate = self.make("candidate")
        override = self.make("override")
        self.assertEqual(env.resolve_project_root([candidate], str(override)), override)

    def test_bad_override_is_named(self):
        with self.assertRaises(DriveRootNotFound) as ctx:
            env.resolve_project_root([self.make("ok")], str(self.base / "nowhere"))
        self.assertIn(OVERRIDE_VAR, str(ctx.exception))

    def test_failure_lists_every_candidate_and_the_override(self):
        candidates = [self.base / "a" / PROJECT_FOLDER, self.base / "b" / PROJECT_FOLDER]
        with self.assertRaises(DriveRootNotFound) as ctx:
            env.resolve_project_root(candidates)
        message = str(ctx.exception)
        for candidate in candidates:
            self.assertIn(str(candidate), message)
        self.assertIn(OVERRIDE_VAR, message)
        self.assertIn("docs/COLAB_ROUNDTRIP.md", message)

    def test_local_candidates_include_each_drive_account(self):
        for account in ("GoogleDrive-a", "GoogleDrive-b"):
            (self.base / "Library" / "CloudStorage" / account).mkdir(parents=True)
        candidates = env.candidate_roots(True, home=self.base, volumes=self.base / "Volumes")
        self.assertEqual(candidates[0], self.base / "Library/CloudStorage/GoogleDrive-a/My Drive" / PROJECT_FOLDER)
        self.assertEqual(candidates[1], self.base / "Library/CloudStorage/GoogleDrive-b/My Drive" / PROJECT_FOLDER)
        self.assertTrue(all(str(c).endswith(str(PROJECT_FOLDER)) for c in candidates))

    def test_colab_candidates_are_under_the_mount(self):
        for candidate in env.candidate_roots(False):
            self.assertTrue(str(candidate).startswith("/content/drive/"))


class LegacyFolderTest(unittest.TestCase):
    NAME = "Legacy Project"

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name) / "My Drive"
        self.base.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def test_found_at_depth(self):
        target = self.base / "Uni" / "Repositories" / self.NAME
        target.mkdir(parents=True)
        self.assertEqual(env.find_legacy_folder(self.NAME, [self.base]), target)

    def test_not_found_below_max_depth(self):
        (self.base / "a" / "b" / "c" / "d" / self.NAME).mkdir(parents=True)
        with self.assertRaises(env.LegacyFolderNotFound) as ctx:
            env.find_legacy_folder(self.NAME, [self.base])
        self.assertIn("shortcut", str(ctx.exception))

    def test_ambiguous_is_refused(self):
        (self.base / self.NAME).mkdir()
        (self.base / "old" / self.NAME).mkdir(parents=True)
        with self.assertRaises(env.LegacyFolderNotFound) as ctx:
            env.find_legacy_folder(self.NAME, [self.base])
        self.assertIn("more than once", str(ctx.exception))

    def test_a_file_of_that_name_is_not_a_folder(self):
        (self.base / self.NAME).write_text("")
        with self.assertRaises(env.LegacyFolderNotFound):
            env.find_legacy_folder(self.NAME, [self.base])

    def test_drive_bases_are_the_parents_of_the_project_candidates(self):
        for base, candidate in zip(env.drive_bases(False), env.candidate_roots(False)):
            self.assertEqual(base / PROJECT_FOLDER, candidate)


class OverrideTest(unittest.TestCase):
    def test_environment_variable(self):
        self.assertEqual(env.read_override(True, environ={OVERRIDE_VAR: "/x"}), "/x")

    def test_local_ignores_secrets(self):
        self.assertIsNone(env.read_override(True, environ={}, secret_reader=lambda name: "/secret"))

    def test_colab_falls_back_to_secret(self):
        self.assertEqual(env.read_override(False, environ={}, secret_reader=lambda name: "/secret"), "/secret")

    def test_environment_beats_secret(self):
        self.assertEqual(env.read_override(False, environ={OVERRIDE_VAR: "/env"},
                                           secret_reader=lambda name: "/secret"), "/env")


class SetupTest(unittest.TestCase):
    def test_pipeline_roots(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / PROJECT_FOLDER
            project.mkdir(parents=True)
            for pipeline, folder in (("blm", "BLM"), ("wlf", "WLF")):
                result = env.setup(pipeline, True, candidates=[project], override="")
                self.assertEqual(result.root, project / folder)
                self.assertEqual(result.root.name, folder)
                self.assertEqual(result.pipeline, pipeline)
                self.assertEqual(result.registry.root, project / folder)
                self.assertIn("runs", result.registry)

    def test_unknown_pipeline(self):
        with self.assertRaises(ValueError):
            env.setup("both", True, candidates=[], override="")

    def test_git_state(self):
        commit, dirty = env.git_state()
        self.assertRegex(commit, r"^([0-9a-f]{40}|unknown)$")
        self.assertIsInstance(dirty, bool)


if __name__ == "__main__":
    unittest.main()
