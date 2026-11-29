# advent-of-code

My Advent of Code solutions + `aoc` CLI for Python, Java, and Go.

## Setup

```bash
./aoc init        # one-time setup after cloning; links this checkout into ~/.local/bin
aoc auth          # paste session cookie from adventofcode.com (or set AOC_SESSION)
aoc auth --check  # verify active account
```

If `init` adds `~/.local/bin` to your shell startup file, open a new shell before running `aoc`.
You can always run `./aoc` directly from the repository root.

## Usage

```bash
aoc                       # interactive menu (fzf if installed, numbered fallback otherwise)
aoc pull 2025 4 [-l py|java|go]  # pull problem, inputs, and scaffold p1/p2 (re-run for Part 2)
aoc lang [py|java|go] [--keep|--force]  # switch or add language for a problem
aoc problem [-o]          # read styled problem.md (or open in Neovim with -o)
                          # emphasis in code blocks lives in .problem.emphasis.json; nvim/problem.lua highlights it
aoc run [-1|-2] [-e|-b|-i FILE] [--pick]  # run against input.txt, example, both, or custom file
aoc copy-p1               # copy Part 1 to Part 2
aoc submit [-1|-2] [-a ANSWER] [--yes]  # submit next unsolved part (runs solution on input.txt) and report the verdict
```

Run `aoc --help` or `aoc <cmd> --help` for all options (`--pick-example`, `--example-index`, `--no-fzf`, `--force`).
