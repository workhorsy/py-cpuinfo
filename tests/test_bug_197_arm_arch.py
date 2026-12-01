import unittest
from cpuinfo import cpuinfo
import helpers


class MockDataSource:
	bits = '32bit'
	cpu_count = 4
	is_windows = False
	arch_string_raw = 'arm'
	uname_string_raw = 'armv7'
	can_cpuid = False


# Confirms fix for: https://github.com/workhorsy/py-cpuinfo/issues/197
# Fails on armv7 FreeBSD where uname -m reports 'arm'
class TestBug197(unittest.TestCase):
	def setUp(self):
		helpers.backup_data_source(cpuinfo)
		helpers.monkey_patch_data_source(cpuinfo, MockDataSource)

	def tearDown(self):
		helpers.restore_data_source(cpuinfo)

	def test_parse_arch_arm(self):
		self.assertEqual(('ARM_7', 32), cpuinfo._parse_arch('arm'))
		self.assertEqual(('ARM_7', 32), cpuinfo._parse_arch('ARM'))

	def test_check_arch_arm(self):
		cpuinfo._check_arch()

	def test_get_cpu_info_internal_arm(self):
		info = cpuinfo._get_cpu_info_internal()
		self.assertEqual('ARM_7', info['arch'])
		self.assertEqual(32, info['bits'])
		self.assertEqual('arm', info['arch_string_raw'])
