package main

import (
	"fmt"
	"os"
	"path/filepath"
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

func printMap(m [][]string) {
	for i := range m {
		for j := range m[i] {
			fmt.Printf(" %s ", m[i][j])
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
				coords := fmt.Sprintf("%s %s %s %s", coord(si, sj), coord(i, sj), coord(i, j), coord(si, j))
				squares = append(squares, coords)
			}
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
	for _ = range set {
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
				squares = append(squares, s...)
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
