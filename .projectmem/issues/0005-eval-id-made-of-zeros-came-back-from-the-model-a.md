# #0005 Eval id made of zeros came back from the model as [CARD_REDACTED]; guard accepted the corrupted armId (ASO pattern allows any text)

- 2026-12-12T04:31:22Z `issue`: Eval id made of zeros came back from the model as [CARD_REDACTED]; guard accepted the corrupted armId (ASO pattern allows any text) [evals/adap_real.py]
- 2026-12-12T04:40:44Z `fix`: The eval id now has hex letters, so the gateway's card-number mask leaves it alone: 3 of 3 failed before, 6 of 6 passed after. The guard accepting any text as the subscription of an Azure id stays open as debt D18. [evals/adap_real.py]
