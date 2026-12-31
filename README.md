# AI-Kernel

## Pre-Commit Secret Scanning

This repository uses [Gitleaks](https://github.com/gitleaks/gitleaks) via a Git `pre-commit` hook to scan staged changes and block commits containing secrets.

1. Install Gitleaks:

   ```bash
   brew install gitleaks
   ```

2. Enable the repository Git hooks:

   ```bash
   git config core.hooksPath .githooks
   ```
