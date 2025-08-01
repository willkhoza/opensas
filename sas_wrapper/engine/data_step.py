import pandas as pd
import numpy as np
from lark import Transformer, Tree, Token
import sys
import os

# Adjust path to import from the parent directory
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from parser.sas_parser import SASParser
from procs.means import proc_means
from procs.print import proc_print
from procs.freq import proc_freq

class SasTransformer(Transformer):
    """
    A Lark Transformer to execute the logic of a SAS program,
    including DATA and PROC steps.
    """
    def __init__(self, context: dict):
        super().__init__()
        self.context = context.copy()
        self._last_df_name = None
        self.proc_results = []
        self.df = None

    # --- Top Level Rules ---
    def program(self, items): return items
    def transform(self, tree: Tree):
        super().transform(tree)
        return self.context, self.proc_results

    # --- DATA Step Execution ---
    def data_step(self, items):
        output_table_name = items[0]
        self.context[output_table_name] = self.df
        self._last_df_name = output_table_name
        self.df = None
        return f"DATA step created '{output_table_name}'"

    # --- PROC Step Execution ---
    def _get_proc_df(self, options):
        if options:
            table_name = options
            if table_name not in self.context:
                raise ValueError(f"PROC table '{table_name}' not found.")
            return self.context[table_name]
        elif self._last_df_name:
            return self.context[self._last_df_name]
        elif len(self.context) == 1:
            return next(iter(self.context.values()))
        raise ValueError("PROC step run with ambiguous context and no DATA= option.")

    def proc_options(self, items): return items[0] if items else None
    def tables_statement(self, items): return [item.value for item in items]

    def proc_means(self, items):
        options = items[0] if items else None
        df = self._get_proc_df(options)
        self.proc_results.append({'proc': 'means', 'result': proc_means(df)})
        return "proc_means finished"

    def proc_print(self, items):
        options = items[0] if items else None
        df = self._get_proc_df(options)
        self.proc_results.append({'proc': 'print', 'result': proc_print(df)})
        return "proc_print finished"

    def proc_freq(self, items):
        options, tables = None, []
        for item in items:
            if isinstance(item, str): options = item
            elif isinstance(item, list): tables = item
        df = self._get_proc_df(options)
        self.proc_results.append({'proc': 'freq', 'result': proc_freq(df, tables)})
        return "proc_freq finished"

    # --- DATA Step Statement Rules ---
    def statements(self, items): pass
    def table_name(self, items): return ".".join(item.value for item in items)
    def set_statement(self, items): self.df = self.context[items[0]].copy()
    def keep_statement(self, items): self.df = self.df[[item.value for item in items]]
    def drop_statement(self, items): self.df = self.df.drop(columns=[item.value for item in items], errors='ignore')
    def rename_statement(self, items): self.df = self.df.rename(columns={items[i].value: items[i+1].value for i in range(0, len(items), 2)})
    def assignment_statement(self, items): self.df[items[0].value] = items[1]
    def if_statement(self, items):
        condition, then_col, then_val = items[0], items[1].value, items[2]
        if len(items) > 3:
            else_col, else_val = items[3].value, items[4]
            if then_col != else_col: raise NotImplementedError("IF/ELSE with different target columns not supported.")
            self.df[then_col] = np.where(condition, then_val, else_val)
        else:
            if then_col not in self.df.columns: self.df[then_col] = np.nan
            self.df[then_col] = np.where(condition, then_val, self.df[then_col])

    # --- Expression Rules ---
    def condition(self, items):
        left, op, right = items[0], items[1].value, items[2]
        return {'=': lambda a,b:a==b, '!=': lambda a,b:a!=b, '<>': lambda a,b:a!=b, '>': lambda a,b:a>b, '<': lambda a,b:a<b, '>=': lambda a,b:a>=b, '<=': lambda a,b:a<=b}[op](left, right)
    def expression(self, items):
        res = items[0]; [res := res + items[i+1] if items[i].value == '+' else res - items[i+1] for i in range(1, len(items), 2)]; return res
    def term(self, items):
        res = items[0]; [res := res * items[i+1] if items[i].value == '*' else res / items[i+1] for i in range(1, len(items), 2)]; return res
    def factor(self, items):
        item = items[0]
        if isinstance(item, Token):
            if item.type == 'NUMBER': return pd.to_numeric(item.value)
            if item.type == 'STRING': return item.value[1:-1]
            if item.type == 'CNAME': return self.df[item.value]
        return item
