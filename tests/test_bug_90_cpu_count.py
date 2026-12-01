import unittest
from unittest import mock
from cpuinfo import cpuinfo
import helpers


# Confirms fix for: https://github.com/workhorsy/py-cpuinfo/issues/90
# Wrong processors count reporting 64 instead of 80 on Windows
class TestBug90(unittest.TestCase):
	def setUp(self):
		helpers.backup_data_source(cpuinfo)

	def tearDown(self):
		helpers.restore_data_source(cpuinfo)

	def test_windows_multi_group_cpu_count(self):
		mock_kernel32 = mock.MagicMock()
		mock_kernel32.GetActiveProcessorCount.return_value = 80
		mock_windll = mock.MagicMock()
		mock_windll.kernel32 = mock_kernel32

		with mock.patch.object(cpuinfo.platform, 'system', return_value='Windows'):
			with mock.patch.object(cpuinfo.multiprocessing, 'cpu_count', return_value=64):
				with mock.patch.object(cpuinfo.ctypes, 'windll', mock_windll, create=True):
					count = cpuinfo._get_cpu_count()

		self.assertEqual(80, count)
		mock_kernel32.GetActiveProcessorCount.assert_called_once_with(0xFFFF)

	def test_windows_fallback_when_api_returns_zero(self):
		mock_kernel32 = mock.MagicMock()
		mock_kernel32.GetActiveProcessorCount.return_value = 0
		mock_windll = mock.MagicMock()
		mock_windll.kernel32 = mock_kernel32

		with mock.patch.object(cpuinfo.platform, 'system', return_value='Windows'):
			with mock.patch.object(cpuinfo.multiprocessing, 'cpu_count', return_value=64):
				with mock.patch.object(cpuinfo.ctypes, 'windll', mock_windll, create=True):
					count = cpuinfo._get_cpu_count()

		self.assertEqual(64, count)

	def test_windows_fallback_when_api_missing(self):
		mock_kernel32 = object()
		mock_windll = mock.MagicMock()
		mock_windll.kernel32 = mock_kernel32

		with mock.patch.object(cpuinfo.platform, 'system', return_value='Windows'):
			with mock.patch.object(cpuinfo.multiprocessing, 'cpu_count', return_value=16):
				with mock.patch.object(cpuinfo.ctypes, 'windll', mock_windll, create=True):
					count = cpuinfo._get_cpu_count()

		self.assertEqual(16, count)

	def test_non_windows_uses_multiprocessing_cpu_count(self):
		with mock.patch.object(cpuinfo.platform, 'system', return_value='Linux'):
			with mock.patch.object(cpuinfo.multiprocessing, 'cpu_count', return_value=128):
				count = cpuinfo._get_cpu_count()

		self.assertEqual(128, count)
