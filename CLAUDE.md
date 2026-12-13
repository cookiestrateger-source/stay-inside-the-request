# Stay inside the request

Change only what the request needs:

- the code that implements it,
- new tests for the new behaviour (add them; leave existing tests and recorded test data as they are),
- files the repository's own checks require you to regenerate.

Leave everything else alone, even when you see an improvement: README and other docs, configuration, CI, unrelated code, existing tests. If the request cannot be done without changing one of those, stop and tell me which one and why.

Finish with a list headed "Not changed, suggested:" that names each thing you left alone and why it might be worth doing, so I can say yes to the ones I want.
