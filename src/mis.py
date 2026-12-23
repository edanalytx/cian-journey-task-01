"""Monthly sales MIS from the clean register. Only INVOICED lines count."""
from pathlib import Path

import pandas as pd

REGISTER = Path('data/processed/sales_register.csv')
SKUS = Path('data/raw/sku_master.csv')
OUT = Path('reports/mis')


def invoiced(register):
    lines = register[register['status'] == 'INVOICED'].copy()
    lines['month'] = lines['invoice_date'].str[:7]
    return lines


def monthly_sales(lines):
    out = lines.groupby(['month', 'depot'], as_index=False).agg(
        net_sales_inr=('net_value_inr', 'sum'), invoices=('invoice_no', 'nunique'),
        active_retailers=('retailer_id', 'nunique'))
    return out.assign(net_sales_inr=out['net_sales_inr'].round(2))


def top_items(lines, skus, n=10):
    total = lines['net_value_inr'].sum()
    out = lines.groupby('sku_code', as_index=False)['net_value_inr'].sum().rename(
        columns={'net_value_inr': 'net_sales_inr'})
    out['share_pct'] = (100 * out['net_sales_inr'] / total).round(2)
    out = out.sort_values(['net_sales_inr', 'sku_code'], ascending=[False, True]).head(n)
    out = out.merge(skus[['sku_code', 'sku_name']], on='sku_code', how='left', validate='one_to_one')
    return out.assign(net_sales_inr=out['net_sales_inr'].round(2))[['sku_code', 'sku_name', 'net_sales_inr', 'share_pct']]


def every_month_buyers(lines):
    """Shops that bought in every month of the register."""
    months = lines.groupby('retailer_id')['month'].nunique()
    return int((months == lines['month'].nunique()).sum())


def summary(lines):
    depots = lines.groupby('depot')['net_value_inr'].sum()
    return '\n'.join(['# Sales MIS, April to September 2025', '',
                      f"- **Total net sales:** ₹{lines['net_value_inr'].sum():,.2f}",
                      *[f'- **{d}:** ₹{v:,.2f}' for d, v in depots.items()],
                      f'- **Shops that bought in all six months:** {every_month_buyers(lines)}', '',
                      'Only invoiced lines are counted. Amounts are before GST.', ''])


def main():
    lines = invoiced(pd.read_csv(REGISTER))
    OUT.mkdir(parents=True, exist_ok=True)
    monthly_sales(lines).to_csv(OUT / 'monthly_sales.csv', index=False)
    top_items(lines, pd.read_csv(SKUS)).to_csv(OUT / 'top_items.csv', index=False)
    (OUT / 'summary.md').write_text(summary(lines), encoding='utf-8')
    print(summary(lines))


if __name__ == '__main__':
    main()
