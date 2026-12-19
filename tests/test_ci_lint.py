"""Regression checks for the legacy lint gate."""
import unittest

from scripts.check_pylint import fingerprints


class LintBaselineTests(unittest.TestCase):
    """Only recorded occurrences may pass the gate."""

    def test_duplicate_excerpt_is_stable_but_growth_fails(self):
        """Compare duplicate blocks by module and size, not Pylint's chosen excerpt."""
        old = {'path': 'app.py', 'symbol': 'duplicate-code', 'obj': '',
               'message': '==a:[1:5]\n==b:[2:6]\nexcerpt a'}
        moved = dict(old, message='==b:[20:24]\n==a:[10:14]\nexcerpt b')
        grown = dict(old, message='==a:[1:6]\n==b:[2:7]\nexcerpt')
        self.assertFalse(fingerprints([moved]) - fingerprints([old]))
        self.assertTrue(fingerprints([grown]) - fingerprints([old]))

    def test_new_findings_and_extra_occurrences_fail(self):
        """A repeated diagnostic still counts as new debt."""
        old = {'path': 'app.py', 'symbol': 'warning', 'obj': 'main', 'message': 'old'}
        new = dict(old, message='new')
        added = fingerprints([old, old, new]) - fingerprints([old])
        self.assertEqual(sum(added.values()), 2)

    def test_line_movement_and_removal_pass(self):
        """Line shifts and debt reduction do not produce false regressions."""
        old = {'path': 'app.py', 'symbol': 'warning', 'obj': 'main', 'message': 'old'}
        self.assertFalse(fingerprints([dict(old, line=10)]) - fingerprints([old]))
        self.assertFalse(fingerprints([]) - fingerprints([old]))
