# validate

`validate_protocol.py` recomputes the primary endpoint from the raw cell outputs, the gzip receipts and `results/freeze.json`, and runs planted-corruption tests. It imports nothing from `src/` or `scripts/`.

```
python3 -B validate/validate_protocol.py results/protocol "$(mktemp -d)/validation.json"
```

The recorded run is `results/protocol-validation.json`: 60 of 60 checks passed, 6 of 6 corruptions rejected.
