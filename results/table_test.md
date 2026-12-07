| run (test, n=180) | accuracy | balanced acc | incorrect P | incorrect R | incorrect F1 | tokens/item |
|---|---|---|---|---|---|---|
| always supports | 0.372 | 0.333 | 0.000 | 0.000 | 0.000 | 0 |
| keyword baseline | 0.439 | 0.427 | 0.423 | 0.683 | 0.522 | 0 |
| v1_1vote | 0.617 | 0.593 | 0.857 | 0.500 | 0.632 | 268 |
| v2_1vote | 0.694 | 0.694 | 0.795 | 0.517 | 0.626 | 585 |

Confusion, always supports (rows gold, columns predicted; errors excluded: 0)

| gold / predicted | supports | partial | does_not_support |
|---|---|---|---|
| supports | 67 | 0 | 0 |
| partial | 53 | 0 | 0 |
| does_not_support | 60 | 0 | 0 |

Confusion, keyword baseline (rows gold, columns predicted; errors excluded: 0)

| gold / predicted | supports | partial | does_not_support |
|---|---|---|---|
| supports | 30 | 5 | 32 |
| partial | 21 | 8 | 24 |
| does_not_support | 18 | 1 | 41 |

Confusion, v1_1vote (rows gold, columns predicted; errors excluded: 0)

| gold / predicted | supports | partial | does_not_support |
|---|---|---|---|
| supports | 63 | 3 | 1 |
| partial | 31 | 18 | 4 |
| does_not_support | 20 | 10 | 30 |

Confusion, v2_1vote (rows gold, columns predicted; errors excluded: 0)

| gold / predicted | supports | partial | does_not_support |
|---|---|---|---|
| supports | 53 | 9 | 5 |
| partial | 9 | 41 | 3 |
| does_not_support | 15 | 14 | 31 |