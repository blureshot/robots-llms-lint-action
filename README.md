# Robots and llms.txt lint

Check explicit crawler rules and a structured llms.txt link directory.

## Input and scope

Set path to a directory containing robots.txt and llms.txt. Give GPTBot, ClaudeBot, PerplexityBot and Google-Extended explicit User-agent groups (sharing allowed) with Allow or Disallow and a slash path or empty value. Wildcards alone do not qualify. This checks syntax and coverage, without simulating access. Start llms.txt with one # title and a > summary. Each ## section needs a list like - [Label](https://example.org/page): optional description. Use absolute HTTP(S) links without literal parentheses. No URL fetching.

## Workflow

Set path to the input in the checkout. The errors output counts findings. Exit code 0 means success, 1 means findings or unreadable input. Requires Bash and Python 3.10+ on the runner. No packages or network access required for validation.

```yaml
name: Validate
on: [push, pull_request]
permissions:
  contents: read
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: blureshot/robots-llms-lint-action@v1
        id: audit
        with:
          path: data/input.site
```

## Local check

```sh
python3 check.py tests/sample.site
python3 -m unittest discover -s tests -v
```

## Reference

[Zondex](https://zondex.io/) | [Usage guide](https://blureshot.github.io/robots-llms-lint-action/)

MIT license. See [LICENSE](LICENSE).
