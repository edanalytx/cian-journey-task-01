"""Two charts for the half-year review, drawn from the MIS files and the clean register."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

from src.mis import REGISTER, SKUS, invoiced

MIS = Path('reports/mis')
OUT = Path('reports/charts')
LAKH = 100_000
SOURCE = 'Source: sales register, April to September 2025, invoiced lines, before GST'


def by_month(monthly):
    """Net sales in lakh: one row per month, one column per depot."""
    return monthly.pivot(index='month', columns='depot', values='net_sales_inr') / LAKH


def category_share(lines, skus):
    sales = lines.merge(skus[['sku_code', 'category']], on='sku_code', validate='many_to_one')
    total = sales.groupby('category')['net_value_inr'].sum()
    return (100 * total / total.sum()).sort_values(ascending=False)


def month_chart(table):
    fig, ax = plt.subplots(figsize=(9, 5))
    labels = pd.to_datetime(table.index + '-01').strftime('%b %Y')
    for depot, colour in zip(table.columns, ('#3b5b7a', '#b5452c')):
        ax.plot(labels, table[depot], marker='o', color=colour, label=depot)
    top = table.sum(axis=1).idxmax()
    ax.set_title(f'Both depots together sold the most in {pd.Timestamp(top + "-01").strftime("%B")}')
    ax.set_xlabel('Month')
    ax.set_ylabel('Net sales (₹ lakh)')
    ax.set_ylim(0, table.max().max() * 1.15)
    ax.legend(title='Depot', loc='lower right')
    fig.text(0.01, 0.01, SOURCE, fontsize=8)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    return fig


def category_chart(share):
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(share.index, share, color='#3b5b7a')
    ax.bar_label(bars, fmt='%.1f%%')
    ax.set_title(f'{share.index[0]} brings {share.iloc[0]:.1f}% of net sales')
    ax.set_xlabel('Item category')
    ax.set_ylabel('Share of net sales (%)')
    fig.text(0.01, 0.01, SOURCE, fontsize=8)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    return fig


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    table = by_month(pd.read_csv(MIS / 'monthly_sales.csv'))
    share = category_share(invoiced(pd.read_csv(REGISTER)), pd.read_csv(SKUS))
    month_chart(table).savefig(OUT / 'net_sales_by_month.png', dpi=120)
    category_chart(share).savefig(OUT / 'category_share.png', dpi=120)
    print(table.assign(total=table.sum(axis=1)).round(2), share.round(1), sep='\n')


if __name__ == '__main__':
    main()
