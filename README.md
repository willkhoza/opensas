# Python SAS Wrapper

This project is an open-source wrapper that allows users to write SAS-style syntax, which is then parsed and executed using Python's data science libraries (primarily pandas, numpy, and statsmodels).

The goal is not to recreate SAS from scratch, but to mimic its essential `DATA` step and `PROC` functionality by translating SAS-like code into Python behind the scenes.

## Usage

The primary way to use this tool is through the command-line interface (CLI).

### Prerequisites
- Python 3.8+
- Required libraries can be installed via pip:
  ```bash
  pip install pandas numpy lark click
  ```

### Running a Script

You can execute a SAS-style script against a CSV input file. The results of any `PROC` steps will be printed to the console.

**Command:**
```bash
python sas_wrapper/cli/main.py --infile <path_to_data.csv> --sasfile <path_to_script.sas> --outfile [optional_output_path.csv]
```

**Example:**
An example script and data file are provided in the `examples/` directory.

```bash
python sas_wrapper/cli/main.py --infile examples/sample_data.csv --sasfile examples/process_data.sas --outfile examples/final_output.csv
```
This command will:
1. Load `examples/sample_data.csv` into a dataframe named `sample_data`.
2. Execute the script `examples/process_data.sas`.
3. Print the results of the `PROC MEANS`, `PROC FREQ`, and `PROC PRINT` steps.
4. Save the newly created `processed_data` dataframe to `examples/final_output.csv`.

## Supported SAS Syntax (MVP)

### `DATA` Step
- `DATA output_table;`
- `SET input_table;`
- `RENAME old_name = new_name ...;`
- `KEEP var1 var2 ...;`
- `DROP var1 var2 ...;`
- `new_var = expression;` (with `+`, `-`, `*`, `/` operators)
- `IF condition THEN assignment;`
- `IF condition THEN assignment; ELSE assignment;`
- Conditions can use `=`, `!=`, `<>`, `>`, `<`, `>=`, `<=` on numbers, strings, and other variables.
- C-style block comments `/* ... */` are supported.

### `PROC` Steps
- `PROC MEANS DATA=table; RUN;`
- `PROC FREQ DATA=table; TABLES var1 var2 ...; RUN;`
- `PROC PRINT DATA=table; RUN;`

If the `DATA=` option is omitted, the `PROC` will run on the most recently created dataset.
