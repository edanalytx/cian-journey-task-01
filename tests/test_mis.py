"""One test for each point. The tiny register has 2 months, 2 depots and 1 cancelled invoice, worked out by hand."""
from pathlib import Path

import pandas as pd

from src.mis import every_month_buyers, invoiced, monthly_sales, summary, top_items

FIX = Path(__file__).parent / 'fixtures'
REGISTER = pd.read_csv(FIX / 'register.csv')
SKUS = pd.read_csv(FIX / 'sku_names.csv')
LINES = invoiced(REGISTER)


def test_ac1_monthly_totals_match_the_hand_count():
    got = monthly_sales(LINES).set_index(['month', 'depot'])
    assert got['net_sales_inr'].to_dict() == {('2025-04', 'Bhubaneswar'): 300, ('2025-04', 'Cuttack'): 300,
                                              ('2025-05', 'Bhubaneswar'): 200, ('2025-05', 'Cuttack'): 200}
    assert got.loc[('2025-04', 'Bhubaneswar'), 'invoices'] == 3       # 4 lines, 3 invoices
    assert len(pd.read_csv('reports/mis/monthly_sales.csv')) == 12


def test_ac2_top_items_highest_first_with_share():
    top = top_items(LINES, SKUS)
    assert list(top['sku_name']) == ['Tea', 'Soap', 'Salt']
    assert list(top['share_pct']) == [55.0, 25.0, 20.0]
    saved = pd.read_csv('reports/mis/top_items.csv')
    assert len(saved) == 10 and saved['net_sales_inr'].is_monotonic_decreasing


def test_ac3_a_shop_counts_once_a_month():
    got = monthly_sales(LINES).set_index(['month', 'depot'])
    assert got.loc[('2025-04', 'Bhubaneswar'), 'active_retailers'] == 1
    assert every_month_buyers(LINES) == 1          # only R1 bought in April and in May


def test_ac4_a_cancelled_invoice_changes_nothing():
    without = invoiced(REGISTER[REGISTER['invoice_no'] != 'C3'])
    assert monthly_sales(LINES).equals(monthly_sales(without))
    assert top_items(LINES, SKUS).equals(top_items(without, SKUS))
    assert summary(LINES) == summary(without)
