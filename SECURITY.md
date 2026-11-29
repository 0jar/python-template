# Security policy for my-package

This is a side project I maintain alongside university. It's not a commercial product and there's no bug bounty either, but I do care about getting security issues fixed quickly and I'd rather hear about a problem from you than find out the hard way.

## Scope

In scope:

- All code inside the `src/my_package/` folder
- CLI input handling and output generation

Out of scope:

- Upstream bugs in third-party dependencies with no project-specific exploit. Please report those directly to their maintainers, though you can still notify me *after reporting upstream* so I can mitigate or pin around it in the meantime.
- Issues that only affect outdated forks and do not apply to the latest codebase in the `main` branch.
- Anything that requires physical access to the user's machine or social engineering against me personally.
- Best-practice suggestions or style nits with no clear demonstrated security impact (open a normal issue for those instead).

Not security issues:

- Regular bugs or feature requests
- Anything that isn't a security vulnerability.

Open a normal issue for those.

## Supported versions

This is a personal project with a single rolling release, only the `main` branch is maintained. There are no long-term version branches to track, and older checkouts are not backported.

## Reporting a vulnerability

Please don't open a public issue for anything that could be actively exploited before a fix ships. Send a private email to me at [security@jarema.me](mailto:security@jarema.me) instead. My PGP key can be found at [https://keys.openpgp.org/vks/v1/by-fingerprint/D5A8DEAE823F6478185C39879BB802C53628AE75](https://keys.openpgp.org/vks/v1/by-fingerprint/D5A8DEAE823F6478185C39879BB802C53628AE75).

> **PGP key fingerprint:** `D5A8 DEAE 823F 6478 185C 3987 9BB8 02C5 3628 AE75`

Alternatively, contact me on Signal at `@jarema.26`.

Either way, please include:

- A description of the issue
- Steps to reproduce, or a minimal proof of concept if you have one
- Your Python version, OS, and the CLI command or flags used
- Your assessment of impact, if you have one

## Response

This is a side project I maintain alongside university, so turnaround on a fix depends on severity. High-impact vulnerabilities get prioritised; lower-impact issues will get queued. I'll patch it and credit you if you want that.

Thanks for taking the time to look at this!
