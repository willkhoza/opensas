import pandas as pd

def proc_freq(df: pd.DataFrame, columns: list[str]):
    """
    Equivalent to SAS PROC FREQ with a TABLES statement.
    Returns value counts for the specified columns.

    Args:
        df: The input DataFrame.
        columns: A list of column names to get frequencies for.

    Returns:
        A dictionary where keys are column names and values are Series
        containing the frequency counts.
    """
    print("\n--- PROC FREQ Results ---")
    results = {}
    if not columns:
        print("Warning: No columns specified in TABLES statement for PROC FREQ.")
        return results

    for col in columns:
        if col in df.columns:
            print(f"\nFrequency counts for: {col}")
            result = df[col].value_counts()
            print(result)
            results[col] = result
        else:
            print(f"\nWarning: Column '{col}' not found in DataFrame.")
    print("-----------------------\n")
    return results
