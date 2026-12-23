"""One test for each point of the story, on tiny files in tests/fixtures/."""
from pathlib import Path

import pandas as pd

from src.clean_register import clean

FIX = Path(__file__).parent / 'fixtures'


def run():
    return clean(pd.read_csv(FIX / 'lines.csv'), pd.read_csv(FIX / 'skus.csv'))


def test_ac1_a_repeated_line_is_kept_once():
    kept, _, counts = run()
    assert len(kept[(kept['invoice_no'] == 'I1') & (kept['line_no'] == 1)]) == 1
    assert counts['repeats_removed'] == 1


def test_ac2_bad_lines_are_set_aside_with_a_reason():
    _, rejected, _ = run()
    assert list(rejected['reason']) == ['missing_date', 'bad_quantity', 'unknown_sku']


def test_ac3_net_value():
    kept, _, _ = run()
    assert kept.iloc[0]['net_value_inr'] == 4900.00


def test_ac4_the_counts_add_up():
    _, _, c = run()
    assert c['lines_read'] == 5
    assert c['lines_read'] == c['repeats_removed'] + c['rejected'] + c['kept']
