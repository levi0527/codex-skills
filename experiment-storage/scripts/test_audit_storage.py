"""Read-only audit regression tests on small temporary directory trees."""
from pathlib import Path
import tempfile
import unittest

from audit_storage import audit


class StorageTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.root = self.base / 'root'
        self.root.mkdir()
        self.source = self.root / 'evidence'
        self.source.write_bytes(b'sample')

    def test_exclude_link_keeps_target(self):
        alias = self.root / 'alias'
        alias.symlink_to('evidence')
        result = audit(self.root, exclude=[alias])
        self.assertEqual(result['regular_file_inodes'], 1)
        self.assertEqual(result['symlink_inodes_not_followed'], 0)

    def test_exclude_through_directory_link_leaves_real_child(self):
        folder = self.root / 'folder'
        folder.mkdir()
        self.source.rename(folder / 'evidence')
        alias = self.root / 'alias'
        alias.symlink_to(folder, target_is_directory=True)
        result = audit(self.root, exclude=[alias / 'evidence'])
        self.assertEqual(result['regular_file_inodes'], 1)
        self.assertEqual(result['symlink_inodes_not_followed'], 1)

    def test_explicit_root_alias_keeps_exclusions(self):
        alias = self.base / 'alias'
        alias.symlink_to(self.root, target_is_directory=True)
        result = audit(alias, exclude=[alias / 'evidence'])
        self.assertEqual(result['regular_file_inodes'], 0)
        self.assertEqual(result['root'], str(self.root.resolve()))

    def test_duplicate_candidates_and_partial_budget(self):
        (self.root / 'hardlink').hardlink_to(self.source)
        (self.root / 'duplicate').write_bytes(self.source.read_bytes())
        result = audit(self.root, min_bytes=0, duplicates=True)
        self.assertEqual(result['regular_file_inodes'], 2)
        self.assertEqual(len(result['duplicate_groups']), 1)
        self.assertEqual(result['duplicate_groups'][0]['distinct_inodes'], 2)
        limited = audit(self.root, min_bytes=0, duplicates=True, max_hash_bytes=1)
        self.assertFalse(limited['scan_complete_within_declared_scope'])
        self.assertEqual(limited['duplicate_groups'], [])
        self.assertEqual(self.source.read_bytes(), b'sample')


if __name__ == '__main__':
    unittest.main()
