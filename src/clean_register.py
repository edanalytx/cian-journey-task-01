"""Clean the billing export: keep each invoice line once, set bad lines aside with a reason, add the net value."""
import json
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pandas as pd

RAW = Path('data/raw')
OUT = Path('data/processed')
REPORT = Path('reports/data_quality.json')
KEY = ['invoice_no', 'line_no']


def net_value(cases, rate, discount):
    """qty_cases x rate_per_case_inr x (1 - discount_pct / 100), rounded to 2 decimals. Decimal keeps paise exact."""
    value = Decimal(str(cases)) * Decimal(str(rate)) * (1 - Decimal(str(discount)) / 100)
    return float(value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def clean(lines, skus):
    """Return (clean lines, rejected lines, counts)."""
    rows = lines.drop_duplicates(KEY, keep='first')
    reason = pd.Series('', index=rows.index)
    reason[~rows['sku_code'].isin(skus['sku_code'])] = 'unknown_sku'
    reason[~(rows['qty_cases'] > 0)] = 'bad_quantity'
    reason[rows['invoice_date'].isna()] = 'missing_date'
    rejected = rows[reason != ''].assign(reason=reason[reason != ''])
    kept = rows[reason == ''].copy()
    kept['net_value_inr'] = [net_value(*r) for r in
                             zip(kept['qty_cases'], kept['rate_per_case_inr'], kept['discount_pct'])]
    counts = {'lines_read': len(lines), 'repeats_removed': len(lines) - len(rows),
              'rejected': len(rejected), 'kept': len(kept)}
    return kept, rejected, counts


def main():
    lines = pd.read_csv(RAW / 'sales_register.csv')
    kept, rejected, counts = clean(lines, pd.read_csv(RAW / 'sku_master.csv'))
    OUT.mkdir(parents=True, exist_ok=True)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    kept.to_csv(OUT / 'sales_register.csv', index=False)
    rejected.to_csv(OUT / 'rejected_lines.csv', index=False)
    REPORT.write_text(json.dumps(counts, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(counts))


if __name__ == '__main__':
    main()
