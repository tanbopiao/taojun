"""陶钧算子行为测试。"""

import unittest
from taojun.core import Taojun, TaojunError


class Engine:
    def start(self):
        return "vroom"


class Gearbox:
    def shift(self):
        return "clunk"


class TestTaojun(unittest.TestCase):
    def setUp(self):
        self.tj = Taojun()

    def test_assemble_in_dependency_order(self):
        self.tj.register_module("engine", Engine)
        self.tj.register_module("gearbox", Gearbox, depends_on=["engine"])
        manifest = self.tj.assemble()
        self.assertEqual(manifest["order"], ["engine", "gearbox"])
        self.assertEqual(manifest["count"], 2)

    def test_missing_dependency(self):
        self.tj.register_module("gearbox", Gearbox, depends_on=["engine"])
        with self.assertRaisesRegex(TaojunError, "缺件"):
            self.tj.assemble()

    def test_cycle_detected(self):
        self.tj.register_module("甲", Engine, depends_on=["乙"])
        self.tj.register_module("乙", Gearbox, depends_on=["甲"])
        with self.assertRaisesRegex(TaojunError, "环依赖"):
            self.tj.assemble()

    def test_interface_check(self):
        self.tj.register_module("engine", Engine, requires_interface=["start", "fly"])
        with self.assertRaisesRegex(TaojunError, "接口不符"):
            self.tj.assemble()
        self.tj2 = Taojun()
        self.tj2.register_module("engine", Engine, requires_interface=["start"])
        self.assertTrue(self.tj2.assemble()["order"] == ["engine"])

    def test_duplicate_module_rejected(self):
        self.tj.register_module("engine", Engine)
        with self.assertRaises(TaojunError):
            self.tj.register_module("engine", Engine)

    def test_blueprint(self):
        self.tj.register_module("engine", Engine, requires_interface=["start"])
        bp = self.tj.blueprint()
        self.assertEqual(bp["engine"]["requires_interface"], ["start"])


if __name__ == "__main__":
    unittest.main()
