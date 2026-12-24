"""陶钧 —— 母机总装算子 v1

道统出处：《汉书·邹阳传》「独化于陶钧之上」；陶钧，制陶之转轮，
引申为造化成物之器。群材入钧，转而成器。

工程映射：体系母机总装层。模块登记（含依赖与接口要求）、
拓扑排序定总装次序、逐模块验接口、成器出总装清单。
缺件不装、环依赖不装、接口不符不装。

铭文：陶钧万物，群材毕集。
"""

from __future__ import annotations

import copy
from typing import Any, Callable, Dict, List, Optional


class TaojunError(Exception):
    """陶钧算子业务异常。"""


class Taojun:
    """母机总装台。

    - register_module：登记模块，声明依赖与接口要求（属性名清单）。
    - assemble：拓扑排序出总装次序，逐模块以验厂函数核接口，
      全过则出总装清单（manifest）。
    - 缺依赖、环依赖、接口缺失均拒绝总装，缺什么报什么。
    """

    def __init__(self) -> None:
        self.modules: Dict[str, Dict[str, Any]] = {}
        self.events: List[Dict[str, Any]] = []

    def _log(self, kind: str, detail: Dict[str, Any]) -> None:
        self.events.append({"kind": kind, "detail": detail})

    def register_module(self, name: str, factory: Callable[[], Any],
                        depends_on: Optional[List[str]] = None,
                        requires_interface: Optional[List[str]] = None) -> None:
        """登记模块：工厂函数、依赖清单、接口要求（属性名）。"""
        if name in self.modules:
            raise TaojunError(f"模块 {name!r} 已入钧，不得重铸")
        self.modules[name] = {"name": name, "factory": factory,
                              "depends_on": list(depends_on or []),
                              "requires_interface": list(requires_interface or [])}
        self._log("module_registered", {"name": name})

    def _topo_order(self) -> List[str]:
        order: List[str] = []
        state: Dict[str, int] = {n: 0 for n in self.modules}

        def visit(node: str) -> None:
            if state[node] == 1:
                raise TaojunError(f"环依赖：{node!r} 自身成环，不得总装")
            if state[node] == 2:
                return
            state[node] = 1
            for dep in self.modules[node]["depends_on"]:
                if dep not in self.modules:
                    raise TaojunError(f"缺件：{node!r} 依赖的 {dep!r} 未入钧")
                visit(dep)
            state[node] = 2
            order.append(node)

        for name in self.modules:
            visit(name)
        return order

    def assemble(self) -> Dict[str, Any]:
        """总装：按次序实例化并验接口，返回总装清单。"""
        order = self._topo_order()
        instances: Dict[str, Any] = {}
        checked: List[str] = []
        for name in order:
            spec = self.modules[name]
            instance = spec["factory"]()
            missing = [attr for attr in spec["requires_interface"]
                       if not hasattr(instance, attr)]
            if missing:
                raise TaojunError(f"接口不符：{name!r} 缺 {missing}")
            instances[name] = instance
            checked.append(name)
            self._log("module_assembled", {"name": name})
        manifest = {"order": checked, "count": len(checked),
                    "modules": {n: type(instances[n]).__name__ for n in checked}}
        self._log("assembled", {"count": manifest["count"]})
        return manifest

    def blueprint(self) -> Dict[str, Any]:
        """总装图：模块依赖与接口要求（只读深拷贝）。"""
        return copy.deepcopy({n: {"depends_on": m["depends_on"],
                                  "requires_interface": m["requires_interface"]}
                              for n, m in self.modules.items()})

    def ledger(self) -> List[Dict[str, Any]]:
        """导出事件留痕（只读深拷贝）。"""
        return copy.deepcopy(self.events)
