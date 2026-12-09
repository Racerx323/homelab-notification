# Workstation qualification result

Accepted for local implementation. The launcher is installed on WSL. No production host contact or deployment occurred.

| Criterion | Outcome | Evidence |
| --- | --- | --- |
| AC-001 | Pass | Both selectors exercised with public release and platform metadata. Local tests rejected the Mailrise development digest and checked the review path. |
| AC-002 | Pass | Local launcher and transaction tests covered cancellation, changed selection, changed predecessor, exact preflight/apply arguments and reuse of the attempt directory. |
| AC-003 | Pass | Substituted service commands exercised successful snapshot and image admission and recovery after candidate startup failure. Launcher tests checked missing evidence, accepted output and rollback reporting. |

Nine Python tests and all three existing shell suites passed. ShellCheck, the readonly/local collision check and Git whitespace validation passed. The workspace vexp helper reported verification unavailable because its active root was outside the Git repository.

Production qualification remains with the operator. Install the reviewed updater on svmf before using the launcher. The acceptance checks cover stopped-state file contents, running images, local HTTP and the SMTP port mapping. End-to-end notification delivery and native rollback remain untested by this change.

## December 8 follow-up

Accepted for production helper deployment and workstation review. Installed comparator SHA-256 e309ab26fd6d78faa8b06434681aa53d84869b3dc81b90989afd166601beedcb and updater SHA-256 1563462c5b3c80ae428103b9f980af2b1d15cca45e5a6c6d90fb43bfd0af34d8 matched reviewed source. Real preflight presented Mailrise 1.4.0 from the stable ARM64 manifest. The verification run cancelled before apply. Production image replacement and recovery still require a release transaction.

## Mailrise production acceptance

The operator approved Mailrise 1.4.0. Receipt upgrade-ldl5ne4u records apply exit 0, verified stopped-state backup, passing Apprise HTTP and Mailrise port checks, and the same Apprise image ID before and after the transaction. Recovery was unnecessary. The fresh-install Mailrise pin now matches the accepted ARM64 digest.

Future workstation upgrades now record the accepted service pins automatically. Local tests covered single-service acceptance, a two-pin update, conflicting edits, cancellation, rollback and a pending closeout after host acceptance. The first production exercise of this workstation-only change awaits a future release.
