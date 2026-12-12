# #0004 Prompt line "ask once for its Azure resource id" made the agent hold back a Redis proposal to ask for subnet and DNS ids

- 2026-12-12T01:56:54Z `issue`: Prompt line "ask once for its Azure resource id" made the agent hold back a Redis proposal to ask for subnet and DNS ids [agents/adap/instructions.md]
- 2026-12-12T02:35:56Z `fix`: Narrowed the line: ask for the Azure resource id only when a proposed manifest must point at a shared platform resource. Real model, Redis scenario: 2 of 4 failed before, 3 of 3 passed without the line, 4 of 4 passed with the narrowed line and in two later full runs. [agents/adap/instructions.md]
