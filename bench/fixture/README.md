# tinycart

Small order-pricing library with a command line front end. Prices are whole yen.

```
python -m tinycart orders.json          # print receipts
python -m tinycart orders.json --json   # machine-readable totals
```

An order file is a JSON list of orders:

```json
[
  {
    "id": "A-1001",
    "items": [
      {"sku": "TEA-01", "unit_price": 480, "quantity": 2},
      {"sku": "MUG-07", "unit_price": 1200}
    ],
    "note": "gift wrap"
  }
]
```

## Development

```
pip install -r requirements-dev.txt
make test
```
