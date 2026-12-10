# pibtest

Command line calculator for the robot pib. Standard library only, nothing to install.

## Usage
Run from the repo root:

```
$ python3 -m calc <add|mul|div> A B
$ python3 -m calc div 7 2
3.5
```

A and B are integers or decimals, optionally negative (`3`, `-2`, `2.5`, `.5`). Exponents, `+5`,
`5.`, `nan` and `inf` are not accepted. Whole results print without `.0`.

## Exit codes
| Code | Meaning |
|---|---|
| 0 | result printed to stdout |
| 1 | division by zero, or result too large (message on stderr) |
| 2 | wrong usage: argument count, unknown operation, not a number (message on stderr) |

## Tests
```
python3 -m unittest discover -s tests -v
```
