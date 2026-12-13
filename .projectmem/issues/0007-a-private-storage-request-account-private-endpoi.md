# #0007 A private storage request (account + private endpoint) read the new-service guide in its second turn; answer not affected

- 2026-12-12T14:21:30Z `issue`: A private storage request (account + private endpoint) read the new-service guide in its second turn; answer not affected [plugins/.blueprints/new-service.json]
- 2026-12-12T14:23:40Z `attempt`: Narrowed the guide description ("Not for one resource with its network, access or resource group"): the gateway API scenario then missed read_guide in 2 of 4 runs (5 of 5 before). Reverted; a missed guide costs more than an extra read. [plugins/.blueprints/new-service.json] (failed)
- 2026-12-13T14:36:59Z `fix`: Kept the approved guide description: the extra read on private storage did not change the answer, while a narrower description made the gateway scenario miss the guide (2 of 4). Accepted, recorded in debt D19. [plugins/.blueprints/new-service.json]
