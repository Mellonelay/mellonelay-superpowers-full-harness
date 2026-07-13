# Observatory examples

Copy these files into a private `.observatory/` directory before editing them:

```bash
install -d -m 700 .observatory
cp runtime/observatory/examples/*.json .observatory/
chmod 600 .observatory/*.json
```

The examples contain no credentials and are not evidence from a real run. Replace identifiers, paths, digests, timestamps, and evidence references with values from the current mission.

- `host-action-request.json` and `host-approval-contracts.json`: observe-only host adapter example that predicts a blocked constraint removal without executing it.
