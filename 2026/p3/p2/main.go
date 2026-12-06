package main

import (
	"fmt"
	"math"
	"os"
	"path/filepath"
	"slices"
	"strings"
)

func getInputPath() string {
	if len(os.Args) > 1 {
		return os.Args[1]
	}
	if _, err := os.Stat("input.txt"); err == nil {
		return "input.txt"
	}
	return filepath.Join("..", "input.txt")
}

func printSquare(ai int, aj int, bi int, bj int, ci int, cj int, di int, dj int, m [][]string) {
	fmt.Printf("Square Found: \n")
	for i := range m {
		for j := range m[i] {
			if (ai == i && aj == j) ||
				(bi == i && bj == j) ||
				(ci == i && cj == j) ||
				(di == i && dj == j) {
				fmt.Printf(" # ")
			} else {
				fmt.Printf(" . ")
			}
		}
		fmt.Println()
	}
}

func parseInput(path string) ([][]string, error) {
	raw, err := os.ReadFile(path)
	if err != nil {
		return nil, err
	}
	trimmed := strings.TrimRight(string(raw), "\r\n")
	if trimmed == "" {
		return nil, nil
	}
	ret := [][]string{}
	for _, input := range strings.Split(trimmed, "\n") {
		ret = append(ret, strings.Split(input, ""))
	}
	return ret, nil
}

func coord(i int, j int) string {
	return fmt.Sprintf("%d-%d", i, j)
}

func findSquares(si int, sj int, m [][]string) []string {
	squares := []string{}
	for i := si + 1; i < len(m[si]); i++ {
		if m[i][sj] != "#" {
			continue
		}
		for j := sj + 1; j < len(m); j++ {
			if m[i][j] != "#" {
				continue
			}
			if i-si != j-sj {
				continue
			}
			if m[si][j] == "#" {
				sc := []string{coord(si, sj), coord(i, sj), coord(i, j), coord(si, j)}
				slices.Sort(sc)
				coords := fmt.Sprintf("%s %s %s %s", sc[0], sc[1], sc[2], sc[3])
				squares = append(squares, coords)
			}
		}

	}
	return squares
}

func abs(x int) int {
	if x < 0 {
		return -x
	}
	return x
}

func length(ai int, aj int, bi int, bj int) float64 {
	di := abs(bi - ai)
	dj := abs(bj - aj)
	return math.Sqrt(float64(di*di + dj*dj))
}

func findRotatedSquares(si int, sj int, m [][]string) []string {
	squares := []string{}
	for i := si; i < len(m[si]); i++ {
		for j := sj; j < len(m); j++ {
			if m[i][j] != "#" || (si == i && sj == j) {
				continue
			}
			di := i - si
			dj := j - sj
			pai, paj := i+dj, j-di
			pbi, pbj := si+dj, sj-di

			if pai < 0 || pai >= len(m) || paj < 0 || paj >= len(m[si]) || pbi < 0 || pbi >= len(m) || pbj < 0 || pbj >= len(m[si]) {
				continue
			}

			if m[pai][paj] != "#" || m[pbi][pbj] != "#" || (si == pai && sj == paj) {
				continue
			}
			sc := []string{coord(si, sj), coord(i, j), coord(pai, paj), coord(pbi, pbj)}
			slices.Sort(sc)
			coords := fmt.Sprintf("%s %s %s %s", sc[0], sc[1], sc[2], sc[3])
			squares = append(squares, coords)
		}

	}
	return squares
}

func countUniqueSquares(squares []string) int {
	set := make(map[string]struct{})
	for _, square := range squares {
		set[square] = struct{}{}
	}
	count := 0
	for range set {
		count++
	}
	return count
}

func solve(lines [][]string) any {
	squares := []string{}
	for i := range lines {
		for j := range lines[i] {
			if lines[i][j] == "#" {
				s := findSquares(i, j, lines)
				t := findRotatedSquares(i, j, lines)
				squares = append(squares, s...)
				squares = append(squares, t...)
			}
		}
	}
	return countUniqueSquares(squares)
}

func main() {
	path := getInputPath()
	lines, err := parseInput(path)
	if err != nil {
		fmt.Fprintf(os.Stderr, "error reading %s: %v\n", path, err)
		os.Exit(1)
	}
	result := solve(lines)
	fmt.Printf("Part 1 (%s): %v\n", filepath.Base(path), result)
}
