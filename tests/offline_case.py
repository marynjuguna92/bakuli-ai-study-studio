import unittest

from scripts.offline import isolated_app


class OfflineCase(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.enterContext(isolated_app())
