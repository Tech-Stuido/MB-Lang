import unittest
from mblang.parser import parse
from mblang.runtime import Interpreter

class LanguageTests(unittest.TestCase):
    def execute(self,source):
        output=[]
        Interpreter(output=output.append).run(parse(source))
        return output
    def test_precedence(self):
        self.assertEqual(self.execute("let x = 4 + 5 * 2\nsay(x)"),["14"])
    def test_if_else(self):
        self.assertEqual(self.execute('if 3 < 4 { say("yes") } else { say("no") }'),["yes"])
    def test_function(self):
        self.assertEqual(self.execute("fn add(a,b) { return a+b }\nsay(add(2,3))"),["5"])
    def test_assignment_and_loop(self):
        self.assertEqual(self.execute("let x=0\nwhile x < 3 { x=x+1 }\nsay(x)"),["3"])
    def test_list_index(self):
        self.assertEqual(self.execute('let a=[10,20]\nsay(a[1])'),["20"])

if __name__=="__main__": unittest.main()
