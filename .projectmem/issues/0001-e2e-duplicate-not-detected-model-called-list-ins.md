# #0001 E2E: duplicate not detected; model called list_instances(kind='StorageAccount') but golden path kind is StorageAccountRequest, exact filter missed PR #2

- 2026-12-11T21:45:33Z `issue`: E2E: duplicate not detected; model called list_instances(kind='StorageAccount') but golden path kind is StorageAccountRequest, exact filter missed PR #2 [adap/inventory.py]
- 2026-12-11T21:46:27Z `fix`: list_instances kind filter is now a case-insensitive substring and the prompt filters by team only; real-model rerun detected pending PR #2 and refused to duplicate (tests/test_inventory.py::test_kind_filter_matches_part_of_the_kind) [adap/inventory.py]
