# InboxCleanerAgent (scaffold)

Run auth (store token in secure store for scaffold):

```bash
python -m inbox_cleaner_agent --config inbox_cleaner_agent/example_config.json auth --provider gmail --token "ya29.dev-token"
```

Run the agent (dry run):

```bash
python -m inbox_cleaner_agent --config inbox_cleaner_agent/example_config.json run --dry-run
```

Output is JSON report. Modify `example_config.json` to match your preferences.
