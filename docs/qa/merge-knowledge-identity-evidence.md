# Dokaz obuke za proveru identiteta u trajnom stanju

Cilj je proveriti prenos lekcije posle stvarnog PR merge-a. Lokalno su izvršeni postojeći Python unittest slučajevi iz izvornog commita `13838ae10d21724ab60a9531ad408294d513208f`. Izvršilac: Codex. Okruženje: izolovani privremeni direktorijum, Python 3.12.14. Sintetičke testne vrednosti pokrivaju ugovor provere, bez browsera i produkcionih podataka.

## Prenosiva lekcija

Pri poređenju dva snimka trajnog stanja proveri **jedinstvenost identiteta u svakom snimku zasebno**, a zatim proveri vezu identiteta sa osobinama koje moraju ostati stabilne. Jednaki skupovi ID-jeva mogu sakriti promenu stabilne osobine, a jednaki neispravni snimci mogu sakriti duplikat. Kada je redosled nebitan i pojedina polja smeju da se menjaju, pozitivna kontrola mora prihvatiti taj slučaj. U drugom projektu izvor stabilnih osobina je njegov ugovor podataka.

## Ulaz i originalni rezultat

- `tools/qa/functional_contract.py` · SHA-256 `0e0b97562726d81def8cf9e41d51bfd26c289087b8115da033f55c7c2fa51f57`
- `tools/qa/test_functional_contract.py` · SHA-256 `e9adbb994ee67f42b0eb94b47605265907f52e2b641fea8112baad204a07383c`

Komanda: `python3 -m unittest -v test_functional_contract.FunctionalContractTests.test_purchase_existing_snail_species_change test_functional_contract.FunctionalContractTests.test_durable_existing_snail_species_change test_functional_contract.FunctionalContractTests.test_durable_duplicate_snail_identity_in_both_snapshots test_functional_contract.FunctionalContractTests.test_durable_snail_order_and_mutable_fields_may_change test_functional_contract.FunctionalContractTests.test_invalid_snail_species_rejected`

Izlazni kod: 0.

```text
test_purchase_existing_snail_species_change (test_functional_contract.FunctionalContractTests.test_purchase_existing_snail_species_change) ... ok
test_durable_existing_snail_species_change (test_functional_contract.FunctionalContractTests.test_durable_existing_snail_species_change) ... ok
test_durable_duplicate_snail_identity_in_both_snapshots (test_functional_contract.FunctionalContractTests.test_durable_duplicate_snail_identity_in_both_snapshots) ... ok
test_durable_snail_order_and_mutable_fields_may_change (test_functional_contract.FunctionalContractTests.test_durable_snail_order_and_mutable_fields_may_change) ... ok
test_invalid_snail_species_rejected (test_functional_contract.FunctionalContractTests.test_invalid_snail_species_rejected) ... ok

----------------------------------------------------------------------
Ran 5 tests in 0.001s

OK
```
