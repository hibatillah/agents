# Checks

Skip a row that does not apply and say so under "Not tested" when skipping it leaves a gap.

## Read

| Where | Look for |
| --- | --- |
| Install hooks: `preinstall`, `postinstall`, `prepare`, `setup.py`, build scripts, in the repo and in its dependencies | Network access, base64, reading environment variables or credential files, starting processes. These are rare in honest install scripts, so treat each as strong |
| Ordinary code | Unknown domains or IP addresses, `eval`, spawned processes, data leaving over HTTP or DNS, code downloaded later, date or host conditions. File access, base64 and environment reads are common in honest code: weak alone |
| Dependency names | Misspellings, reordered words or synonyms of well-known packages; packages from URLs or git branches |
| Lockfile | Present, committed and resolving to the expected registry |
| Release or published files | Differences from the source. Rebuilds differ for harmless reasons too, so read each difference |
| Model and dataset files | Pickle files and loader scripts that execute code |
| CI workflows | Broad token permissions, printed secrets, untrusted input in shell steps |
| Known advisories | Query OSV (`https://osv.dev`) for the dependencies. It misses new malware |
| Text files, issues, comments | Instructions aimed at an AI |
| Repo age, maintainers, history | A first signal only. Metadata can be forged, and stars are not evidence |

A search hit is a place to read, not a finding.

## Isolated run

1. Create the sandbox. Add no credentials. A sandbox in the user's cloud account costs them quota: tell them its name, do not link it to a project that holds secrets, check for injected account tokens before running anything, and delete it when done, including when the run stops early.
2. Record processes, file changes and network connections, then install.
3. Import or start it and use its main feature. Some code waits until then.
4. Where a date, delay or platform condition appears, shift the clock, wait longer and match the user's operating system.
5. Report what was recorded and for how long. Quiet behaviour proves little: code can detect a sandbox or wait.

## Hosted tools

When the thing to trust is a website or online service, the server's code may differ from the repository, and the evidence for checking this from outside is thin. Say so. Check what can be seen: third-party scripts and session recording in the network log, what forms send, the OAuth scopes requested, and the privacy policy against what is collected. Advise a throwaway account and fake data first.

## Advice for use

When the user goes ahead: an ordinary account, only the folders and domains it needs, a separate limited API key, no automatic updates, and check the changes before taking a new version.
