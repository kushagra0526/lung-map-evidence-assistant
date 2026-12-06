| run (dev, n=128) | accuracy | balanced acc | incorrect P | incorrect R | incorrect F1 | tokens/item |
|---|---|---|---|---|---|---|
| always supports | 0.336 | 0.333 | 0.000 | 0.000 | 0.000 | 0 |
| keyword baseline | 0.422 | 0.387 | 0.417 | 0.714 | 0.526 | 0 |
| v1_1vote | 0.555 | 0.544 | 0.774 | 0.490 | 0.600 | 271 |
| v2a_1vote | 0.547 | 0.526 | 0.688 | 0.673 | 0.680 | 528 |
| v2_1vote | 0.695 | 0.703 | 0.791 | 0.694 | 0.739 | 590 |

Confusion, always supports (rows gold, columns predicted; errors excluded: 0)

| gold / predicted | supports | partial | does_not_support |
|---|---|---|---|
| supports | 43 | 0 | 0 |
| partial | 36 | 0 | 0 |
| does_not_support | 49 | 0 | 0 |

Confusion, keyword baseline (rows gold, columns predicted; errors excluded: 0)

| gold / predicted | supports | partial | does_not_support |
|---|---|---|---|
| supports | 18 | 1 | 24 |
| partial | 10 | 1 | 25 |
| does_not_support | 11 | 3 | 35 |

Confusion, v1_1vote (rows gold, columns predicted; errors excluded: 0)

| gold / predicted | supports | partial | does_not_support |
|---|---|---|---|
| supports | 36 | 1 | 6 |
| partial | 24 | 11 | 1 |
| does_not_support | 16 | 9 | 24 |

Confusion, v2a_1vote (rows gold, columns predicted; errors excluded: 0)

| gold / predicted | supports | partial | does_not_support |
|---|---|---|---|
| supports | 27 | 7 | 9 |
| partial | 20 | 10 | 6 |
| does_not_support | 11 | 5 | 33 |

Confusion, v2_1vote (rows gold, columns predicted; errors excluded: 0)

| gold / predicted | supports | partial | does_not_support |
|---|---|---|---|
| supports | 25 | 11 | 7 |
| partial | 4 | 30 | 2 |
| does_not_support | 8 | 7 | 34 |