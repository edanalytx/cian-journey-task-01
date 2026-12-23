"""Summarise the generated data and pipeline outputs for TTRP."""
import json
import math
from pathlib import Path

from data_sha import data_sha


def dataset(path):
    import pandas as pd

    df = pd.read_parquet(path)
    df['forecast_month'] = df['forecast_month'].astype(str)
    columns = list(df.columns)
    for name in ('buys_next_month', 'orders_3m', 'units_3m', 'value_3m'):
        df[name]
    months = {}
    for month, group in df.groupby('forecast_month'):
        months[month] = dict(rows=len(group), ones=int(group['buys_next_month'].sum()),
                             orders_3m=int(group['orders_3m'].sum()), units_3m=int(group['units_3m'].sum()),
                             value_3m=round(float(group['value_3m'].sum()), 2))
    return dict(columns=columns, months=months)


def splits(paths):
    import pandas as pd

    result = dict(months={}, rows={}, ones={})
    for name, path in paths.items():
        df = pd.read_parquet(path)
        result['months'][name] = sorted(df['forecast_month'].astype(str).unique())
        result['rows'][name] = len(df)
        result['ones'][name] = int(df['buys_next_month'].sum())
    return result


SMALL = 60      # a report with this many rows or fewer is listed in full, a longer file as totals
MAX_FILES = 30
MAX_COLUMNS = 40


def number(value):
    """A cell as a number ("1,250.00", "15%" and "\u20b950" count too), else None."""
    try:
        parsed = float(value.replace(',', '').replace('%', '').replace('\u20b9', '').strip())
    except ValueError:
        return None
    return round(parsed, 6) if math.isfinite(parsed) else None


def table(path):
    import pandas as pd

    df = pd.read_csv(path, dtype=str, keep_default_na=False, encoding='utf-8-sig')
    df.columns = [str(c).strip() for c in df.columns]
    result = dict(rows=len(df), columns=list(df.columns)[:MAX_COLUMNS], values={}, sums={})
    for i, name in enumerate(result['columns']):
        cells = df.iloc[:, i]
        numbers = [number(c) for c in cells]
        if len(df) <= SMALL:
            if any(n is not None for n in numbers):
                result['values'][name] = numbers
        elif all(n is not None or not c.strip() for n, c in zip(numbers, cells)):
            result['sums'][name] = round(math.fsum(n for n in numbers if n is not None), 2)
        if name == 'reason':
            result['reasons'] = {str(k).strip()[:60]: int(v) for k, v in cells.value_counts().head(20).items()}
    return result


def csv_files():
    paths = sorted(p for root in ('data/processed', 'reports') for p in Path(root).rglob('*.csv') if p.is_file())
    return {p.as_posix(): read_summary(table, p) for p in paths[:MAX_FILES]}


def read_summary(read, source):
    try:
        return read(source)
    except Exception as exc:
        return {'error': f'{type(exc).__name__}: {str(exc)[:200]}'}


if __name__ == '__main__':
    raw = Path('data/raw')
    processed = Path('data/processed/customer_month.parquet')
    paths = {name: Path(f'data/splits/{name}.parquet') for name in ('train', 'validation')}
    paths['test'] = Path('data/sealed/test_labels.parquet')
    digest = None
    try:
        if raw.is_dir():
            digest = data_sha(raw)
    except OSError:
        pass
    result = dict(v=1, data_sha=digest,
                  dataset=read_summary(dataset, processed) if processed.is_file() else None,
                  splits=read_summary(splits, paths) if all(p.is_file() for p in paths.values()) else None,
                  files=csv_files())
    print('TTRP-OUTPUTS ' + json.dumps(result, sort_keys=True, separators=(',', ':')))
