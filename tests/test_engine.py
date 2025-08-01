import unittest
import pandas as pd
import numpy as np
import sys
import os

# Adjust path to import from the parent directory
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sas_wrapper.parser.sas_parser import SASParser
from sas_wrapper.engine.data_step import SasTransformer

class TestSasEngine(unittest.TestCase):

    def setUp(self):
        """Set up a parser and a sample DataFrame for each test."""
        self.parser = SASParser()
        self.sample_df = pd.DataFrame({
            'id': [1, 2, 3, 4, 5],
            'name': ['A', 'B', 'C', 'D', 'E'],
            'salary': [50000, 75000, 62000, 98000, 40000],
            'dept': ['hr', 'it', 'it', 'hr', 'it']
        })
        self.context = {'indata': self.sample_df}

    def test_full_data_step_logic(self):
        """Test a DATA step with multiple operations."""
        sas_code = """
            DATA outdata;
                SET indata;
                RENAME dept=department;
                monthly_salary = salary / 12;
                IF department = 'it' THEN tech_bonus = 1000;
                ELSE tech_bonus = 0;
                KEEP id monthly_salary tech_bonus;
            RUN;
        """
        transformer = SasTransformer(context=self.context)
        final_context, _ = transformer.transform(self.parser.parse(sas_code))

        output_df = final_context.get('outdata')
        self.assertIsNotNone(output_df)

        # Create the expected DataFrame letting pandas infer dtypes.
        # This correctly results in int64 for id/tech_bonus and float64 for monthly_salary.
        expected_df = pd.DataFrame({
            'id': [1, 2, 3, 4, 5],
            'monthly_salary': [50000/12, 75000/12, 62000/12, 98000/12, 40000/12],
            'tech_bonus': [0, 1000, 1000, 0, 1000]
        })

        pd.testing.assert_frame_equal(output_df, expected_df)

    def test_proc_execution(self):
        """Test that PROC steps run correctly."""
        sas_code_procs = """
            PROC MEANS DATA=indata;
            RUN;
            PROC FREQ DATA=indata;
                TABLES dept;
            RUN;
        """
        transformer = SasTransformer(context=self.context)
        _, proc_results = transformer.transform(self.parser.parse(sas_code_procs))

        self.assertEqual(len(proc_results), 2)

        # Check PROC MEANS result
        means_result = proc_results[0]['result']
        self.assertAlmostEqual(means_result.loc['mean', 'salary'], self.sample_df['salary'].mean())

        # Check PROC FREQ result
        freq_result = proc_results[1]['result']
        self.assertEqual(freq_result['dept']['it'], 3)
        self.assertEqual(freq_result['dept']['hr'], 2)

if __name__ == '__main__':
    unittest.main()
