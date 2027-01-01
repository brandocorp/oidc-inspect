import os
import tempfile
import unittest

import configdigest

# The same value is pinned in countersign's Go tests. If it changes, every
# signature made so far stops matching.
VECTOR = {"main.tf": b"a", "b/c.tf": b"bc"}
VECTOR_DIGEST = "sha256:018e18e028ee7b463ed682a800063bfdeb63055e1e4ba25787db995991da0c09"


class Digest(unittest.TestCase):
    def test_matches_countersign(self):
        self.assertEqual(configdigest.digest(VECTOR), VECTOR_DIGEST)

    def test_order_and_names_matter(self):
        self.assertEqual(configdigest.digest({"a": b"1", "b": b"2"}), configdigest.digest({"b": b"2", "a": b"1"}))
        self.assertNotEqual(configdigest.digest({"ab": b"c"}), configdigest.digest({"a": b"bc"}))

    def test_skips_git_and_providers(self):
        with tempfile.TemporaryDirectory() as root:
            files = {"main.tf": b"a", "b/c.tf": b"bc", ".git/HEAD": b"x", ".terraform/p": b"y", "b/.terraform/q": b"z"}
            for rel, data in files.items():
                path = os.path.join(root, rel)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "wb") as f:
                    f.write(data)
            self.assertEqual(configdigest.digest(configdigest.read_files(root)), VECTOR_DIGEST)

    def test_refuses_symlinks(self):
        with tempfile.TemporaryDirectory() as root:
            os.symlink("/etc/hosts", os.path.join(root, "link.tf"))
            with self.assertRaises(SystemExit):
                configdigest.read_files(root)


if __name__ == "__main__":
    unittest.main()
