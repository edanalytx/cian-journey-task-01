# Half-year sales review for an FMCG distributor

Cleans the billing export of two depots.

## Run it

```bash
make setup
make data
make test
```

`make data` reads `data/raw/sales_register.csv` and `data/raw/sku_master.csv`, and writes:

- `data/processed/sales_register.csv`: clean lines with `net_value_inr`
- `data/processed/rejected_lines.csv`: bad lines, each with a reason
- `reports/data_quality.json`: lines read, repeats removed, rejected and kept

Repeats (same invoice and line number) are removed first. If a line has more than one problem, the reason is the first of: missing date, bad quantity, unknown item.

## How to rebuild

On a fresh copy, run `make setup` and then `make data describe`. This makes the clean register, the files in `reports/mis/` and the charts in `reports/charts/` again from `data/raw/`. The note `reports/h1_review.md` is written by hand from those files.
