# Language detection support

DevAid's language detector is a static project-inventory feature. It identifies languages from common project manifests and source-file extensions, including mixed-language repositories. It does not execute source code, install toolchains, compile projects, or claim full semantic/static-analysis coverage for every recognized language.

## Scope

- Used by `devaid analyze PATH`.
- Included in the full `devaid doctor PATH` report.
- Applies to local directories and temporary clones scanned by Remote Doctor.
- Skips common generated and vendor directories such as `.git`, virtual environments, `node_modules`, `dist`, and `build`.
- Detection is heuristic: extensions shared by multiple languages (for example `.pl`, `.m`, and `.v`) can be ambiguous.

## Deep-analysis boundaries

Language recognition is separate from language-specific checks. Python and JavaScript/TypeScript have selected dedicated diagnostics; other languages are identified for inventory and project context, but are not automatically passed through those analyzers. Compiler, linter, formatter, and framework checks should be added as separately tested integrations.

## Extending detection

Add a language name and its conventional source extensions to `_SOURCE_LANGUAGE_EXTENSIONS` in `apps/cli/src/devaid/analyzers/project.py`, then add tests for both positive detection and ignored vendor/build directories.
