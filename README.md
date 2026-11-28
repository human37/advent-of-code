# advent-of-code

My Advent of Code solutions + `aoc` CLI (`~/.local/bin/aoc`) for Python, Java, and Go.

## Setup

```bash
aoc auth          # paste session cookie from adventofcode.com (or set AOC_SESSION)
aoc auth --check  # verify active account
```

## Usage

```bash
aoc                       # interactive menu (fzf if installed, numbered fallback otherwise)
aoc pull 2025 4 [-l py|java|go]  # pull problem, inputs, and scaffold p1/p2 (re-run for Part 2)
aoc lang [py|java|go] [--keep|--force]  # switch or add language for a problem
aoc problem [-o]          # read styled problem.md (or open in Neovim with -o)
aoc run [-1|-2] [-e|-b|-i FILE] [--pick]  # run against input.txt, example, both, or custom file
aoc copy-p1               # copy Part 1 to Part 2
```

Run `aoc --help` or `aoc <cmd> --help` for all options (`--pick-example`, `--example-index`, `--no-fzf`, `--force`).
