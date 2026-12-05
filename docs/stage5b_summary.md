### F1 by variant, configuration and test set

| model | variant | ISOT test / A: ISOT only | ISOT test / C: ISOT + WELFake | WELFake held-out test / A: ISOT only | WELFake held-out test / C: ISOT + WELFake |
|---|---|---|---|---|---|
| Linear SVM | dates | 0.9871 | 0.9690 | 0.6397 | 0.9119 |
| Linear SVM | dates + boilerplate | 0.9870 | 0.9683 | 0.6383 | 0.9064 |
| Linear SVM | dates + boilerplate + sources | 0.9870 | 0.9671 | 0.6401 | 0.9037 |
| Linear SVM | none | 0.9870 | 0.9671 | 0.6412 | 0.9163 |
| Logistic Regression | dates | 0.9832 | 0.9657 | 0.6450 | 0.9099 |
| Logistic Regression | dates + boilerplate | 0.9835 | 0.9646 | 0.6439 | 0.9023 |
| Logistic Regression | dates + boilerplate + sources | 0.9830 | 0.9652 | 0.6454 | 0.9001 |
| Logistic Regression | none | 0.9834 | 0.9651 | 0.6465 | 0.9147 |

### Gain of mixed training (C over A)

| model | variant | A: ISOT only | C: ISOT + WELFake | gain of C over A (WELFake) | change of C vs A (ISOT) |
|---|---|---|---|---|---|
| Linear SVM | dates | 0.6397 | 0.9119 | 0.2722 | -0.0181 |
| Linear SVM | dates + boilerplate | 0.6383 | 0.9064 | 0.2681 | -0.0187 |
| Linear SVM | dates + boilerplate + sources | 0.6401 | 0.9037 | 0.2636 | -0.0199 |
| Linear SVM | none | 0.6412 | 0.9163 | 0.2751 | -0.0199 |
| Logistic Regression | dates | 0.6450 | 0.9099 | 0.2649 | -0.0175 |
| Logistic Regression | dates + boilerplate | 0.6439 | 0.9023 | 0.2583 | -0.0189 |
| Logistic Regression | dates + boilerplate + sources | 0.6454 | 0.9001 | 0.2547 | -0.0178 |
| Logistic Regression | none | 0.6465 | 0.9147 | 0.2681 | -0.0183 |

### Strongest words of the mixed Logistic Regression

| index | none -> FAKE | dates -> FAKE | dates + boilerplate -> FAKE | dates + boilerplate + sources -> FAKE | none -> REAL | dates -> REAL | dates + boilerplate -> REAL | dates + boilerplate + sources -> REAL |
|---|---|---|---|---|---|---|---|---|
| 0 | video | video | video | video | said | said | said | said |
| 1 | read | read | read | read | president donald | president donald | president donald | president donald |
| 2 | october | breaking | watch | breaking | twitter | twitter | thursday | thursday |
| 3 | breaking | hillary | hillary | hillary | follow | follow | tuesday | tuesday |
| 4 | just | watch | breaking | watch | thursday | thursday | friday | wednesday |
| 5 | watch | just | just | just | tuesday | tuesday | wednesday | friday |
| 6 | hillary | obama | obama | obama | friday | friday | monday | monday |
| 7 | 2016 | anti | anti | anti | wednesday | wednesday | breitbart | key pamkeynen |
| 8 | november | photo | source | photo | monday | monday | ms | pamkeynen |
| 9 | obama | today | photo | source | said statement | said statement | said statement | said statement |
| 10 | anti | source | today | america | https | pic twitter | percent | ms |
| 11 | today | america | 21wire | today | ms | ms | sunday | sunday |
| 12 | photo | 21wire | gop | snip | pic twitter | https | saturday | percent |
| 13 | source | getty | america | entire story | follow twitter | sunday | milo | saturday |
| 14 | november 2016 | gop | entire | trump | sunday | saturday | pam key | said thursday |
