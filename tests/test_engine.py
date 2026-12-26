import unittest
from unittest.mock import patch
from codeguard.core import identity,decision,static_check,test_one,verify_counterexample
from codeguard.oracle import expected,InvalidInput
from codeguard.reviewer import parse_review

R={"sample_id":"s-test","problem_id":"10055","sha256":"abc"}
def unit(status):
    return identity(R,"unit",status,{})
def static(status="PASS"):
    return identity(R,"static",status,{"warnings":[]})
def ai(status):
    return identity(R,"ai",status,{})
class Engine(unittest.TestCase):
    def test_pass_and_style_only(self):
        e=[unit("PASS"),static(),ai("PASS")]
        self.assertEqual(decision(R,"alice",e)["decision"],"PASS")
    def test_error_vs_failure(self):
        e=[unit("TOOL_ERROR"),static(),ai("PASS")]
        self.assertEqual(decision(R,"alice",e)["decision"],"REVIEW")
        e=[unit("FAIL"),static(),ai("TOOL_ERROR")]
        self.assertEqual(decision(R,"alice",e)["decision"],"BLOCK")
    def test_ai_error_does_not_block_ci(self):
        e=[unit("PASS"),static(),ai("TOOL_ERROR")]
        self.assertEqual(decision(R,"traditional",e)["decision"],"PASS")
        self.assertEqual(decision(R,"alice",e)["decision"],"REVIEW")
        self.assertEqual(decision(R,"any_veto",e)["decision"],"REVIEW")
    def test_ai_only_veto(self):
        e=[unit("PASS"),static(),ai("FAIL")]
        self.assertEqual(decision(R,"any_veto",e)["decision"],"BLOCK")
        self.assertEqual(decision(R,"alice",e)["decision"],"REVIEW")
        reproduction=identity(R,"counterexample","REPRODUCED",{})
        self.assertEqual(decision(R,"alice",e,reproduction)["decision"],"BLOCK")
    def test_mismatch(self):
        foreign=dict(unit("FAIL"),sha256="other")
        self.assertEqual(decision(R,"alice",[foreign,static(),ai("PASS")])["decision"],"REVIEW")
    def test_missing(self):
        self.assertEqual(decision(R,"alice",[unit("PASS"),static()])["decision"],"REVIEW")
    def test_syntax(self):
        self.assertEqual(static_check(R,"if :")["status"],"SYNTAX_ERROR")
    def test_execution_tool_error(self):
        with patch("codeguard.core.subprocess.run",side_effect=FileNotFoundError):
            self.assertEqual(test_one("print(1)","10055","1 2\n")["status"],"TOOL_ERROR")
        self.assertEqual(test_one("raise ValueError()","10055","1 2\n")["status"],"FAIL")
    def test_counterexample(self):
        code="a,b=map(int,input().split());print(b-a)"
        self.assertEqual(verify_counterexample(R,code,{"status":"FAIL","counterexample_input":"8 3"})["status"],"REPRODUCED")
        self.assertEqual(verify_counterexample(R,code,{"status":"FAIL","counterexample_input":"3 8"})["status"],"NOT_REPRODUCED")
        self.assertEqual(verify_counterexample(R,code,{"status":"FAIL","counterexample_input":"-3 8"})["status"],"INVALID_INPUT")
    def test_oracle(self):
        self.assertEqual(expected("10035","99 1\n0 0\n"),"2 carry operations.\n")
        self.assertEqual(expected("10041","1\n3 20 1 3\n"),"19\n")
        self.assertEqual(expected("100","1 3\n"),"1 3 8\n")
        self.assertEqual(expected("10929","209\n0\n"),"209 is a multiple of 11.\n")
        with self.assertRaises(InvalidInput):
            expected("10929","209")
    def test_json(self):
        v=parse_review('{"verdict":"PASS","reason":"correct","counterexample_input":null,"style_notes":[]}')
        self.assertEqual(v["verdict"],"PASS")
        with self.assertRaises(ValueError):
            parse_review('{"verdict":"FAIL"}')
if __name__=="__main__":
    unittest.main()

