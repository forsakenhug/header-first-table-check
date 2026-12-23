# Header-First Table Check

A small Python CLI for pipelines where the JSON table is an array of arrays and the first array names the columns. It catches malformed rows before import and normalizes an empty header with no data rows to the canonical empty table.

    echo '[[]]' | python header_first_table.py
    # []

A named header alone is kept, as are all cells and nulls in rows that match the header width. A non-array row, a mismatched row width, or data rows without columns return exit 1 and no output. The tool reads stdin and writes only normalized JSON to stdout; diagnostics go to stderr.

This is deliberately the header-first format, not a validator for object rows, headerless tables, unique column names, or per-column value types. Valid tables with named columns are emitted byte-for-byte, including numeric spellings and formatting.

    python -m unittest -v
