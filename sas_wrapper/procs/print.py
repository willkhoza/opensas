import pandas as pd

def proc_print(df: pd.DataFrame, n: int = 10):
    """
    Equivalent to SAS PROC PRINT.
    Prints the first N rows of the DataFrame.

    Args:
        df: The input DataFrame.
        n: The number of rows to print.

    Returns:
        A DataFrame containing the first n rows.
    """
    print(f"\n--- PROC PRINT Results (First {n} Rows) ---")
    result = df.head(n)
    print(result)
    print("----------------------------------------\n")
    return result
