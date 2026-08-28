import os
import importlib.util


def load_seed_module():
    here = os.path.dirname(__file__)
    path = os.path.abspath(os.path.join(here, "..", "scripts", "seed_transactions.py"))
    spec = importlib.util.spec_from_file_location("seed_transactions", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_apply_bad_data_count():
    mod = load_seed_module()
    rows = mod.generate_transactions(10)
    mutated, report = mod.apply_bad_data(rows, rate=0.3, seed=1, severity="high")
    assert len(report) == max(1, int(len(rows) * 0.3))


def test_missing_field_mutation():
    mod = load_seed_module()
    rows = mod.generate_transactions(5)
    mutated, report = mod.apply_bad_data(rows, rate=0.4, seed=2, severity="low")
    assert any(r["mutation"] == "missing_field" for r in report)
    for r in report:
        if r["mutation"] == "missing_field":
            # one of the after fields (amount/counterparty/status) should be None
            assert any(x is None for x in r["after"][1:])
            break


def test_bad_timestamp_mutation():
    mod = load_seed_module()
    rows = mod.generate_transactions(5)
    mutated, report = mod.apply_bad_data(rows, rate=0.4, seed=3, severity="medium")
    assert any(r["mutation"] == "bad_timestamp" for r in report)
    for r in report:
        if r["mutation"] == "bad_timestamp":
            assert isinstance(r["after"][3], str) and r["after"][3].startswith("BAD-DATE-")
            break
