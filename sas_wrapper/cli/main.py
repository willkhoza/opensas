import click
import pandas as pd
from pathlib import Path
import sys
import os

# Adjust path to import from the parent package
sys.path.append(str(Path(__file__).resolve().parents[1]))
from parser.sas_parser import SASParser
from engine.data_step import SasTransformer

@click.command()
@click.option(
    '--infile',
    required=True,
    type=click.Path(exists=True, dir_okay=False, resolve_path=True),
    help='Path to the input CSV data file.'
)
@click.option(
    '--sasfile',
    required=True,
    type=click.Path(exists=True, dir_okay=False, resolve_path=True),
    help='Path to the .sas script file to execute.'
)
@click.option(
    '--outfile',
    type=click.Path(dir_okay=False, resolve_path=True),
    help='Optional: Path to save the final created dataset as a CSV.'
)
def run(infile, sasfile, outfile):
    """
    A simple SAS wrapper that executes SAS-like scripts using Python.
    """
    click.echo("--- SAS Wrapper CLI ---")

    # 1. Load input data
    try:
        input_df = pd.read_csv(infile)
        # Use the file stem as the initial table name in the context
        input_table_name = Path(infile).stem
        context = {input_table_name: input_df}
        click.echo(f"✅ Loaded input data from '{infile}' into table '{input_table_name}'.")
    except Exception as e:
        click.echo(f"❌ Error loading input file: {e}", err=True)
        sys.exit(1)

    # 2. Load SAS script
    try:
        with open(sasfile, 'r') as f:
            sas_code = f.read()
        click.echo(f"✅ Loaded SAS script from '{sasfile}'.")
    except Exception as e:
        click.echo(f"❌ Error reading SAS file: {e}", err=True)
        sys.exit(1)

    # 3. Initialize and run the parser and transformer
    try:
        click.echo("\n--- Executing SAS Program ---")
        parser = SASParser()
        transformer = SasTransformer(context=context)

        parsed_tree = parser.parse(sas_code)
        final_context, proc_results = transformer.transform(parsed_tree)
        click.echo("--- Execution Complete ---")

    except Exception as e:
        click.echo(f"\n❌ An error occurred during execution: {e}", err=True)
        sys.exit(1)

    # 4. Save output file if requested
    if outfile:
        # Save the last created dataset
        last_created_table = transformer._last_df_name
        if last_created_table and last_created_table in final_context:
            try:
                final_df = final_context[last_created_table]
                final_df.to_csv(outfile, index=False)
                click.echo(f"\n✅ Successfully saved final dataset '{last_created_table}' to '{outfile}'.")
            except Exception as e:
                click.echo(f"❌ Error saving output file: {e}", err=True)
                sys.exit(1)
        else:
            click.echo("\n⚠️ Warning: --outfile was specified, but no new dataset was created to save.")

    click.echo("\nSAS Wrapper execution finished successfully.")

if __name__ == '__main__':
    run()
