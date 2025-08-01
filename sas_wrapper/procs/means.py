import pandas as pd

def proc_means(df: pd.DataFrame):
    """
    Equivalent to SAS PROC MEANS.
    Returns the output of pandas.DataFrame.describe().

    Args:
        df: The input DataFrame.

    Returns:
        A DataFrame containing the descriptive statistics.
    """
    print("\n--- PROC MEANS Results ---")
    result = df.describe()
    print(result)
    print("------------------------\n")
    return result
