# #0002 Real-model evals (gateway model): redis-without-golden-path and private-storage-without-standard do not open the PR after confirmation; model also called nonexistent memory_search

- 2026-12-11T21:51:43Z `issue`: Real-model evals (gateway model): redis-without-golden-path and private-storage-without-standard do not open the PR after confirmation; model also called nonexistent memory_search [evals/adap_real.py]
- 2026-12-11T21:59:37Z `attempt`: Added 'platform policy' source to proposal contract and looped over repeated pauses in evals; rerun still 4/6: redis scenario outdated (Basic C0 retiring, agent re-asks) and gateway DLP redacts zero GUIDs as [CARD_REDACTED] [evals/adap_real.py] (partial)
- 2026-12-11T22:08:07Z `fix`: Full real-model eval run 6/6 on the gateway model after: platform policy source in proposal contract, eval loop over repeated pauses, Redis scenario on Azure Managed Redis, non-zero GUIDs (gateway DLP) [evals/adap_real.py]
