import unittest
import sys
import os
from lark import Lark, exceptions

# Adjust path to import from the parent directory
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sas_wrapper.parser.sas_parser import SASParser

class TestSASParser(unittest.TestCase):

    def setUp(self):
        """Set up a new parser for each test."""
        self.parser = SASParser()

    def test_parses_valid_data_step(self):
        """Test that a full-featured DATA step is parsed without error."""
        code = """
            DATA work.employees;
                SET work.raw_data;
                RENAME old_col=new_col;
                IF salary > 50000 THEN high_earner = 1; ELSE high_earner = 0;
                bonus = salary * 0.1;
                KEEP id name bonus;
                DROP old_col;
            RUN;
        """
        try:
            self.parser.parse(code)
        except exceptions.LarkError as e:
            self.fail(f"Parser failed on valid DATA step code: {e}")

    def test_parses_valid_proc_steps(self):
        """Test that various PROC steps are parsed without error."""
        code = """
            PROC MEANS DATA=my_data;
            RUN;

            PROC FREQ;
                TABLES cat_var;
            RUN;

            PROC PRINT;
            RUN;
        """
        try:
            self.parser.parse(code)
        except exceptions.LarkError as e:
            self.fail(f"Parser failed on valid PROC step code: {e}")

    def test_rejects_invalid_syntax(self):
        """Test that the parser raises an exception for invalid syntax."""
        code = """
            DATA my_data
            SET my_input;  // Missing semicolon
            RUN;
        """
        with self.assertRaises(exceptions.LarkError, msg="Parser should fail on missing semicolon"):
            self.parser.parse(code)

    def test_rejects_misplaced_keyword(self):
        """Test that the parser rejects misplaced keywords."""
        code = """
            DATA my_data;
                SET my_input;
                KEEP;  // KEEP requires variable names
            RUN;
        """
        with self.assertRaises(exceptions.LarkError, msg="Parser should fail on KEEP without variables"):
            self.parser.parse(code)

if __name__ == '__main__':
    unittest.main()
