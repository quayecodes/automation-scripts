# automation-scripts

[![Python](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/quayecodes/automation-scripts?style=social)](https://github.com/quayecodes/automation-scripts/stargazers)

Practical, standalone automation scripts for system admins, DevOps engineers, security teams, Git users, cloud operators, and AI-assisted workflows.

Each script:
- runs with `python path/to/script.py`
- uses `argparse` for every command-line interface
- prints polished output with [`rich`](https://rich.readthedocs.io/)
- supports `.env` files through `python-dotenv`
- includes a usage docstring with flags and examples

## Repository Layout

- `01-system/` disk cleanup, process monitoring, system health reporting
- `02-devops/` Docker cleanup, Nginx config generation, server provisioning
- `03-git/` bulk repo cloning, branch cleanup, commit statistics
- `04-security/` port scanning, SSL inspection, failed login analysis
- `05-cloud/` AWS S3 backup, GCP instance listing, cloud cost reporting
- `06-ai-tools/` log summarization, commit message generation
- `07-network/` ping monitoring, bandwidth tracking, DNS batch lookups

## GIF / Demo Placeholders

Add category demo GIFs here when you record walkthroughs:

### 01-system
`docs/demos/01-system.gif`

### 02-devops
`docs/demos/02-devops.gif`

### 03-git
`docs/demos/03-git.gif`

### 04-security
`docs/demos/04-security.gif`

### 05-cloud
`docs/demos/05-cloud.gif`

### 06-ai-tools
`docs/demos/06-ai-tools.gif`

### 07-network
`docs/demos/07-network.gif`

## Quick Start

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

## Why This Repo?

This repo is built for real operational work:

- automate cleanup so developer workstations stay fast
- standardize Docker and Nginx maintenance without memorizing commands
- clone, audit, and clean Git repositories in bulk
- scan ports, validate SSL, and review authentication failures quickly
- back up data, inventory cloud instances, and summarize cost usage
- use LLMs to reduce repetitive log triage and commit drafting
- monitor network reachability and throughput from a single CLI toolkit

## Full Usage Examples

### 01-system

```bash
python 01-system/disk_cleanup.py --paths "%TEMP%" "C:\\Windows\\Temp" --older-than-days 7 --dry-run
python 01-system/process_monitor.py --top 15 --interval 2 --iterations 3
python 01-system/system_health_report.py --output reports/system-health.md --json reports/system-health.json
```

### 02-devops

```bash
python 02-devops/docker_cleanup.py --all --volumes --dry-run
python 02-devops/nginx_auto_config.py --domain example.com --root /var/www/example --output example.conf
python 02-devops/server_provisioning.py --profile web --output provision.sh --include-docker --include-nginx
```

### 03-git

```bash
python 03-git/bulk_repo_cloner.py --input repos.txt --dest cloned --depth 1
python 03-git/branch_cleanup.py --base main --delete-merged --protect-branches main develop
python 03-git/commit_stats_generator.py --repo . --since 30d --output commit-stats.md
```

### 04-security

```bash
python 04-security/port_scanner.py --host 127.0.0.1 --ports 1-1024 --top-services
python 04-security/ssl_checker.py --host example.com --json ssl-report.json
python 04-security/failed_login_monitor.py --log-file /var/log/auth.log --since 24h
```

### 05-cloud

```bash
python 05-cloud/aws_s3_backup.py --source data --bucket my-bucket --prefix backups/data --dry-run
python 05-cloud/gcp_instance_lister.py --project my-gcp-project --format table
python 05-cloud/cost_usage_report.py --csv billing-export.csv --group-by service --output cost-report.md
```

### 06-ai-tools

```bash
python 06-ai-tools/summarize_logs_with_llm.py --log-file app.log --model gpt-4.1-mini
python 06-ai-tools/auto_generate_commit_messages.py --repo . --staged --style conventional
```

### 07-network

```bash
python 07-network/ping_monitor.py --hosts 1.1.1.1 8.8.8.8 --count 5 --interval 1
python 07-network/bandwidth_tracker.py --interval 2 --iterations 10
python 07-network/dns_lookup_batch_tool.py --input domains.txt --records A MX TXT --output dns-report.md
```

## Contributing

Contributions are welcome:

1. Fork the repo
2. Create a feature branch
3. Keep scripts standalone and argument-driven
4. Add or update docs and examples
5. Open a pull request with a focused change set

Suggested contribution ideas:
- add Windows-specific variants where needed
- add JSON export flags to every script
- add tests for parsers and formatters
- add GitHub Actions linting and packaging checks

## License

MIT

