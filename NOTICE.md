# Attribution

This is the official MathTranslations (数译) agent skill. Its workflow comes
from:

- MathTranslations, "Guide / 数学翻译指南"
- <https://mathtranslations.org/guide/>
- Accessed 2026-08-22

The repository follows that workflow in the root `SKILL.md`, `references/`,
the `skills/` collection, and deterministic audit scripts. It does not include
a copy of the site's live terminology database.

Book projects use `mathtranslation.cls` v3.x (ctexbook). That class is
maintained with the book and is not part of this repository. The repository
does include the authorized single-file ctexart template. The MathTranslations
logo is no longer distributed with this repository.

The twelve specialized skills under `skills/` were contributed by a friend of
the maintainer, who agreed to their public release in this repository. They
have since been edited here.

The template profile was derived by inspecting the user-supplied archive
`MathTranslations-Template.c9598d4a8d56.zip` on 2026-08-22. Its SHA-256 was
`F74809A3B63F2AE1FD8C7554EF3B43D8AD8C7240969838DB928BD3CF529BF2EF`.
The archive contained `MathTranslations-Template.tex`,
`MathTranslations-Template.pdf`, and `logo.pdf`.

The MathTranslations founder and copyright holder authorized
`MathTranslations-Template.tex` and `logo.pdf` for inclusion and distribution
in this repository under the MIT License. The compiled example PDF is not
included because it is not required by the skill.

The official archive was renamed to `mathtranslations-translation-template.zip`
and re-inspected on 2026-08-23 (SHA-256
`4C2E5AD1C81646B4E8AD53F4B5FD5BAA7D477C749915E32CF52B5EE71F85F12E`). The
updated `assets/mathtranslations-translation-template.tex` derives from that
authorized archive under the same MIT-License authorization, and the earlier
`MathTranslations-Template.*` name refers to previous releases of the same
template. The logo was previously distributed as `assets/logo.pdf` under the
same authorization; it is no longer included in this repository.
