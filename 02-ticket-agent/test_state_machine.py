# -*- coding: utf-8 -*-
"""项目二状态机与确认判定的测试（只依赖标准库 + tools.py，不调用大模型）。

运行（在 02-ticket-agent 目录下）：
    python test_state_machine.py
"""

import os
import sys
import tempfile
import unittest

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

import tools


class StateMachineTest(unittest.TestCase):
    def setUp(self):
        # 用临时文件替换 tickets.json，避免污染仓库里的 data/tickets.json
        self._old_file = tools.TICKET_FILE
        self._tmp = tempfile.TemporaryDirectory()
        tools.TICKET_FILE = os.path.join(self._tmp.name, "tickets.json")
        tools.PENDING.clear()

    def tearDown(self):
        tools.TICKET_FILE = self._old_file
        tools.PENDING.clear()
        self._tmp.cleanup()

    def _register(self, order_id="A123", issue="没收到货"):
        """第一次调用 create_ticket：只登记，返回 pending_id。"""
        r = tools.create_ticket(order_id, issue)
        self.assertIn("NEED_CONFIRM", r)
        self.assertIn("pending_id=", r)
        pid = r.split("pending_id=")[1].split("。")[0].strip()
        return pid

    # ---- 原 5 个状态机用例 ----
    def test_01_first_call_only_registers(self):
        pid = self._register()
        self.assertEqual(len(tools.PENDING), 1)
        self.assertEqual(tools.PENDING[pid]["status"], "WAIT_CONFIRM")
        self.assertFalse(os.path.exists(tools.TICKET_FILE))

    def test_02_second_call_before_confirm_rejected(self):
        pid = self._register()
        r = tools.create_ticket("A123", "没收到货", pending_id=pid)
        self.assertIn("ERROR", r)
        self.assertFalse(os.path.exists(tools.TICKET_FILE))

    def test_03_confirmed_but_mismatched_params_rejected(self):
        pid = self._register("A123", "没收到货")
        self.assertTrue(tools.mark_confirmed(pid))
        r = tools.create_ticket("B456", "要退款", pending_id=pid)
        self.assertIn("ERROR", r)
        self.assertFalse(os.path.exists(tools.TICKET_FILE))

    def test_04_confirmed_same_params_writes(self):
        pid = self._register("A123", "没收到货")
        self.assertTrue(tools.mark_confirmed(pid))
        r = tools.create_ticket("A123", "没收到货", pending_id=pid)
        self.assertIn("工单已创建", r)
        self.assertTrue(os.path.exists(tools.TICKET_FILE))
        self.assertEqual(len(tools._load_json(tools.TICKET_FILE)), 1)

    def test_05_replay_same_pending_rejected(self):
        pid = self._register("A123", "没收到货")
        tools.mark_confirmed(pid)
        tools.create_ticket("A123", "没收到货", pending_id=pid)
        r = tools.create_ticket("A123", "没收到货", pending_id=pid)
        self.assertIn("ERROR", r)

    # ---- 复审发现的新漏洞：确认判定 ----
    def test_06_negative_sentence_does_not_confirm(self):
        for q in ["不同意，先别建", "不同意", "不确认", "先别建", "不要建"]:
            self.assertFalse(tools.is_confirm(q), q)

    def test_07_daily_question_does_not_confirm(self):
        for q in ["可以帮我查一下物流吗", "好像还没到", "你好", "确认一下物流", "是不是还没到"]:
            self.assertFalse(tools.is_confirm(q), q)
        # 状态没有被误改
        pid = self._register()
        self.assertFalse(tools.is_confirm("可以帮我查一下物流吗"))
        self.assertEqual(tools.PENDING[pid]["status"], "WAIT_CONFIRM")

    def test_08_affirmative_whole_sentence(self):
        for q in ["确认", "确定", "同意", "是的", "可以", "好的", "没问题", "好", "y", "YES", "确认。", " 确认 "]:
            self.assertTrue(tools.is_confirm(q), q)

    def test_09_only_latest_pending_confirmed(self):
        p1 = self._register("A123", "没收到货")
        p2 = self._register("B456", "要退款")
        self.assertEqual(tools.latest_pending_id(), p2)
        self.assertTrue(tools.mark_confirmed(p2))
        self.assertEqual(tools.PENDING[p1]["status"], "WAIT_CONFIRM")
        self.assertEqual(tools.PENDING[p2]["status"], "CONFIRMED")

    def test_10_mark_confirmed_without_id_refused(self):
        pid = self._register()
        self.assertFalse(tools.mark_confirmed())
        self.assertFalse(tools.mark_confirmed(None))
        self.assertEqual(tools.PENDING[pid]["status"], "WAIT_CONFIRM")
        # 传一个不存在的 id 也不能确认任何一项
        self.assertFalse(tools.mark_confirmed("not-exist"))
        self.assertEqual(tools.PENDING[pid]["status"], "WAIT_CONFIRM")


if __name__ == "__main__":
    unittest.main(verbosity=2)
