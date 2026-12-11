# #0003 list_instances' team filter never reached the model: Agno reserves the tool parameter name `team` and hides it

- 2026-12-11T22:58:39Z `issue`: list_instances' team filter never reached the model: Agno reserves the tool parameter name `team` and hides it [adap/tools.py]
- 2026-12-11T22:58:43Z `fix`: Renamed the argument to `team_name`; tests/test_agent.py now asserts the schema the model receives for list_instances is {team_name, kind} and that the filter reaches the tool. [adap/tools.py]
