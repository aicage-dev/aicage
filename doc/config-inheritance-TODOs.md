# Configuration inheritance contract TODOS

Addition to [Configuration inheritance contract](config-inheritance.md).

## TODO

## TBD: output (to stderr?) with menu-none and/or tty

Example:
<!-- markdownlint-disable line-length -->

<!-- pyml disable line-length -->
```text
(.venv) stefan@Legion2-Nobara ~/development/github/aicage/test-project$ aicage --entrypoint bash --menu none -- codex
[aicage] Preparing image ghcr.io/aicage/aicage:codex-ubuntu (logs: /home/stefan/.aicage/logs/image/pull/ghcr.io_aicage_aicage_codex-ubuntu-20261203T214939Z.log)...
[aicage] Pulling image ghcr.io/sigstore/cosign/cosign@sha256:7d08ec40d6f6fd9ced81a498c367ee6d4dd90d73218f58a791f78661bdbef769 (logs: /home/stefan/.aicage/logs/image/pull/ghcr.io_sigstore_cosign_cosign@sha256_7d08ec40d6f6fd9ced81a498c367ee6d4dd90d73218f58a791f78661bdbef769-20261203T214940Z.log)...
[aicage] Pulling [########################] 100% 63.8 MiB/63.8 MiB layers 1/16
[aicage] Pulling image ghcr.io/aicage/aicage:codex-ubuntu (logs: /home/stefan/.aicage/logs/image/pull/ghcr.io_aicage_aicage_codex-ubuntu-20261203T214939Z.log)...
[aicage] Pulling [########################] 100% 160.4 MiB/160.4 MiB layers 1/7
root@24477274adf8:/#
```
<!-- pyml enable line-length -->

<!-- markdownlint-disable line-length -->
While this is nice with `--menu none`, when running `aicage` from an IDE plugin or so (no-tty then), can it throw off
the client (IDE plugin)? If so we should think about logging to file only without tty (while possibly keeping it for
`--menu none` with tty).
