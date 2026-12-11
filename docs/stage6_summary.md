### H1 and H2: Mann-Whitney U tests (Fake vs Real; positive r = Fake larger)

| hypothesis | dataset | feature | median Real | median Fake | rank-biserial r | size | p (Holm) | Fake higher? |
|---|---|---|---|---|---|---|---|---|
| H1 | ISOT | Sentiment of text (VADER) | 0.2263 | -0.3542 | -0.09428 | negligible | 1.659e-56 | no |
| H1 | ISOT | Sentiment of title (VADER) | 0 | -0.128 | -0.143 | negligible | 1.329e-131 | no |
| H2 | ISOT | Exclamation marks per 1,000 chars | 0 | 0 | 0.2882 | small | 0 | yes |
| H2 | ISOT | Share of ALL-CAPS words | 0.001299 | 0.00678 | 0.3005 | small | 0 | yes |
| H2 | ISOT | Question marks per 1,000 chars | 0 | 0 | 0.4343 | medium | 0 | yes |
| -- | ISOT | Article length (words) | 355 | 373 | 0.08922 | negligible | 7.058e-51 | yes |
| -- | ISOT | Title length (words) | 10 | 14 | 0.7414 | large | 0 | yes |
| H1 | WELFake (not in ISOT) | Sentiment of text (VADER) | 0.6229 | 0 | -0.09445 | negligible | 8.552e-36 | no |
| H1 | WELFake (not in ISOT) | Sentiment of title (VADER) | 0 | 0 | -0.01753 | negligible | 0.01583 | no |
| H2 | WELFake (not in ISOT) | Exclamation marks per 1,000 chars | 0 | 0 | 0.1514 | small | 2.479e-176 | yes |
| H2 | WELFake (not in ISOT) | Share of ALL-CAPS words | 0.00241 | 0.006452 | 0.2446 | small | 4.733e-236 | yes |
| H2 | WELFake (not in ISOT) | Question marks per 1,000 chars | 0 | 0 | 0.1044 | negligible | 3.57e-53 | yes |
| -- | WELFake (not in ISOT) | Article length (words) | 782 | 399 | -0.3478 | medium | 0 | no |
| -- | WELFake (not in ISOT) | Title length (words) | 10 | 10 | 0.04166 | negligible | 4.974e-08 | yes |

### Direction agreement between the two datasets

| hypothesis | feature | ISOT | WELFake (not in ISOT) | same direction |
|---|---|---|---|---|
| -- | Article length (words) | 0.08922 | -0.3478 | False |
| -- | Title length (words) | 0.7414 | 0.04166 | True |
| H1 | Sentiment of text (VADER) | -0.09428 | -0.09445 | True |
| H1 | Sentiment of title (VADER) | -0.143 | -0.01753 | True |
| H2 | Exclamation marks per 1,000 chars | 0.2882 | 0.1514 | True |
| H2 | Question marks per 1,000 chars | 0.4343 | 0.1044 | True |
| H2 | Share of ALL-CAPS words | 0.3005 | 0.2446 | True |

### H3: association with dataset artefacts

| test | chi2 | dof | p | Cramer's V | reading |
|---|---|---|---|---|---|
| ISOT: subject x label | 3.855e+04 | 6 | 0 | 1 | artefact almost determines the label |
| ISOT: (Reuters) tag x label | 3.765e+04 | 1 | 0 | 0.9882 | artefact almost determines the label |
| WELFake (not in ISOT): (Reuters) tag x label | 10.07 | 1 | 0.001503 | 0.0205 | weak |

(articles per dataset and class: ISOT / Fake: 17,359; ISOT / Real: 21,189; WELFake (not in ISOT) / Fake: 10,559; WELFake (not in ISOT) / Real: 13,423)
