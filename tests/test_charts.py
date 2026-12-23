import pandas as pd
import pytest

from src.charts import by_month, category_chart, category_share, month_chart

MONTHLY = pd.DataFrame({'month': ['2025-04', '2025-04', '2025-05', '2025-05'], 'depot': ['Bhubaneswar', 'Cuttack'] * 2,
                        'net_sales_inr': [200000, 300000, 400000, 350000]})
LINES = pd.DataFrame({'sku_code': ['A', 'B', 'C'], 'net_value_inr': [20.0, 50.0, 30.0]})
SKUS = pd.DataFrame({'sku_code': ['A', 'B', 'C'], 'category': ['Snacks', 'Dairy', 'Snacks']})


def test_month_chart_has_a_line_per_depot_in_lakh():
    ax = month_chart(by_month(MONTHLY)).axes[0]
    assert {t.get_label(): list(t.get_ydata()) for t in ax.lines} == {'Bhubaneswar': [2, 4], 'Cuttack': [3, 3.5]}
    assert 'lakh' in ax.get_ylabel() and ax.get_xlabel() and ax.get_title()


def test_category_shares_are_largest_first_and_add_up():
    share = category_share(LINES, SKUS)
    assert list(share.index) == ['Dairy', 'Snacks'] and share.sum() == pytest.approx(100)
    assert [t.get_text() for t in category_chart(share).axes[0].texts] == ['50.0%', '50.0%']
