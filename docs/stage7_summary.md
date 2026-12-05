### Subsets

| subset | Real | Fake | median words Real | median words Fake |
|---|---|---|---|---|
| all | 809 | 910 | 29.0 | 13.0 |
| non-media claims | 809 | 395 | 29.0 | 13.0 |
| real with summary vs non-media claims | 699 | 395 | 33.0 | 13.0 |
| length-matched | 425 | 425 | 13.0 | 13.0 |
| length-matched + non-media | 372 | 372 | 13.0 | 13.0 |
| title only | 809 | 910 | 29.0 | 13.0 |

### Trivial baselines

| subset | baseline | n | accuracy | F1 (Fake) | precision | recall Fake | specificity (Real) | ROC-AUC |
|---|---|---|---|---|---|---|---|---|
| all | always Real | 1719 | 0.471 | 0.000 | 0.000 | 0.000 | 1.000 | 0.500 |
| all | length only (CV) | 1719 | 0.713 | 0.755 | 0.690 | 0.833 | 0.578 | 0.743 |
| all | keyword rule: media words -> Fake | 1719 | 0.758 | 0.712 | 0.961 | 0.566 | 0.974 | 0.770 |
| non-media claims | always Real | 1204 | 0.672 | 0.000 | 0.000 | 0.000 | 1.000 | 0.500 |
| non-media claims | length only (CV) | 1204 | 0.672 | 0.411 | 0.500 | 0.349 | 0.829 | 0.739 |
| non-media claims | keyword rule: media words -> Fake | 1204 | 0.654 | 0.000 | 0.000 | 0.000 | 0.974 | 0.487 |
| real with summary vs non-media claims | always Real | 1094 | 0.639 | 0.000 | 0.000 | 0.000 | 1.000 | 0.500 |
| real with summary vs non-media claims | length only (CV) | 1094 | 0.717 | 0.605 | 0.609 | 0.600 | 0.783 | 0.807 |
| real with summary vs non-media claims | keyword rule: media words -> Fake | 1094 | 0.620 | 0.000 | 0.000 | 0.000 | 0.970 | 0.485 |
| length-matched | always Real | 850 | 0.500 | 0.000 | 0.000 | 0.000 | 1.000 | 0.500 |
| length-matched | length only (CV) | 850 | 0.500 | 0.544 | 0.500 | 0.598 | 0.402 | 0.491 |
| length-matched | keyword rule: media words -> Fake | 850 | 0.772 | 0.708 | 0.983 | 0.553 | 0.991 | 0.772 |
| length-matched + non-media | always Real | 744 | 0.500 | 0.000 | 0.000 | 0.000 | 1.000 | 0.500 |
| length-matched + non-media | length only (CV) | 744 | 0.492 | 0.468 | 0.491 | 0.446 | 0.538 | 0.473 |
| length-matched + non-media | keyword rule: media words -> Fake | 744 | 0.496 | 0.000 | 0.000 | 0.000 | 0.992 | 0.496 |
| title only | always Real | 1719 | 0.471 | 0.000 | 0.000 | 0.000 | 1.000 | 0.500 |
| title only | length only (CV) | 1719 | 0.713 | 0.755 | 0.690 | 0.833 | 0.578 | 0.743 |
| title only | keyword rule: media words -> Fake | 1719 | 0.758 | 0.712 | 0.961 | 0.566 | 0.974 | 0.770 |

### Models (not retrained)

| subset | model | n | accuracy | F1 (Fake) | recall Fake | specificity (Real) | ROC-AUC |
|---|---|---|---|---|---|---|---|
| all | ISOT-only LR | 1719 | 0.739 | 0.741 | 0.703 | 0.780 | 0.839 |
| all | Mixed LR | 1719 | 0.702 | 0.773 | 0.960 | 0.412 | 0.861 |
| all | Mixed SVM | 1719 | 0.694 | 0.762 | 0.926 | 0.433 | 0.840 |
| all | Mixed NB | 1719 | 0.616 | 0.484 | 0.341 | 0.926 | 0.774 |
| all | Mixed RF | 1719 | 0.695 | 0.752 | 0.871 | 0.497 | 0.760 |
| non-media claims | ISOT-only LR | 1204 | 0.666 | 0.460 | 0.433 | 0.780 | 0.705 |
| non-media claims | Mixed LR | 1204 | 0.580 | 0.591 | 0.924 | 0.412 | 0.743 |
| non-media claims | Mixed SVM | 1204 | 0.573 | 0.570 | 0.861 | 0.433 | 0.711 |
| non-media claims | Mixed NB | 1204 | 0.678 | 0.257 | 0.170 | 0.926 | 0.684 |
| non-media claims | Mixed RF | 1204 | 0.599 | 0.569 | 0.808 | 0.497 | 0.670 |
| real with summary vs non-media claims | ISOT-only LR | 1094 | 0.678 | 0.493 | 0.433 | 0.817 | 0.743 |
| real with summary vs non-media claims | Mixed LR | 1094 | 0.630 | 0.643 | 0.924 | 0.464 | 0.779 |
| real with summary vs non-media claims | Mixed SVM | 1094 | 0.621 | 0.621 | 0.861 | 0.485 | 0.748 |
| real with summary vs non-media claims | Mixed NB | 1094 | 0.667 | 0.269 | 0.170 | 0.948 | 0.720 |
| real with summary vs non-media claims | Mixed RF | 1094 | 0.654 | 0.627 | 0.808 | 0.567 | 0.723 |
| length-matched | ISOT-only LR | 850 | 0.699 | 0.704 | 0.718 | 0.680 | 0.781 |
| length-matched | Mixed LR | 850 | 0.598 | 0.706 | 0.965 | 0.231 | 0.812 |
| length-matched | Mixed SVM | 850 | 0.592 | 0.695 | 0.929 | 0.254 | 0.783 |
| length-matched | Mixed NB | 850 | 0.631 | 0.505 | 0.376 | 0.885 | 0.695 |
| length-matched | Mixed RF | 850 | 0.579 | 0.673 | 0.868 | 0.289 | 0.649 |
| length-matched + non-media | ISOT-only LR | 744 | 0.551 | 0.491 | 0.433 | 0.669 | 0.586 |
| length-matched + non-media | Mixed LR | 744 | 0.573 | 0.683 | 0.922 | 0.223 | 0.642 |
| length-matched + non-media | Mixed SVM | 744 | 0.555 | 0.658 | 0.858 | 0.253 | 0.600 |
| length-matched + non-media | Mixed NB | 744 | 0.522 | 0.255 | 0.164 | 0.879 | 0.561 |
| length-matched + non-media | Mixed RF | 744 | 0.539 | 0.634 | 0.798 | 0.280 | 0.509 |
| title only | ISOT-only LR | 1719 | 0.644 | 0.674 | 0.695 | 0.587 | 0.728 |
| title only | Mixed LR | 1719 | 0.582 | 0.709 | 0.962 | 0.155 | 0.772 |
| title only | Mixed SVM | 1719 | 0.575 | 0.698 | 0.927 | 0.179 | 0.745 |
| title only | Mixed NB | 1719 | 0.571 | 0.456 | 0.340 | 0.832 | 0.612 |
| title only | Mixed RF | 1719 | 0.532 | 0.663 | 0.871 | 0.150 | 0.543 |

### Bootstrap 95% intervals (subset all)

| model | specificity | spec 95% CI | recall Fake | recall 95% CI |
|---|---|---|---|---|
| ISOT-only LR | 0.780 | 0.752 to 0.806 | 0.703 | 0.673 to 0.732 |
| Mixed LR | 0.412 | 0.380 to 0.446 | 0.960 | 0.947 to 0.972 |
| Mixed SVM | 0.433 | 0.399 to 0.466 | 0.926 | 0.909 to 0.944 |
| Mixed NB | 0.926 | 0.909 to 0.943 | 0.341 | 0.311 to 0.371 |
| Mixed RF | 0.497 | 0.460 to 0.531 | 0.871 | 0.849 to 0.892 |
