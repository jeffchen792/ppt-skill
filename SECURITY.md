# Security Policy

## Reporting a vulnerability

Please report security issues privately via GitHub's
[private vulnerability reporting](https://docs.github.com/en/code-security/security-advisories/guidance-on-reporting-and-writing-information-about-vulnerabilities/privately-reporting-a-security-vulnerability)
on this repository, rather than opening a public issue.

## Scope

This project is a set of agent skills, design references and local Python
scripts. It does not run a server, collect telemetry, or require API keys.
Scripts run locally; any AI service usage happens through the agent tool
you choose to run the skills with.

## Secrets

Never commit credentials. The repository `.gitignore` excludes `.env*`,
key files and generated `output/`. If you find a committed secret, report
it privately as above.
