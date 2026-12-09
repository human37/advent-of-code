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

func parseInput(path string) ([]string, error) {
	raw, err := os.ReadFile(path)
	if err != nil {
		return nil, err
	}
	trimmed := strings.TrimRight(string(raw), "\r\n")
	if trimmed == "" {
		return nil, nil
	}
	return strings.Split(trimmed, "\n"), nil
}

func matches(line string, sub string) (bool, string) {
	subBytes := []byte(sub)
	for i := range line {
		r := i % len(subBytes)
		if line[i] == subBytes[r] {
			continue
		}
		if line[i] == '?' {
			continue
		}
		if subBytes[r] == '?' {
			subBytes[r] = line[i]
			continue
		}
		return false, ""
	}
	return true, string(subBytes)
}

func numberOfInstructions(line string) int {
	substr := ""
	for i := range line {
		substr = fmt.Sprintf("%s%c", substr, line[i])
		if t, ss := matches(line, substr); t {
			return len(ss)
		}

	}
	return 0
}

func solve(lines []string) any {
	sum := 0
	for _, line := range lines {
		sum += numberOfInstructions(line)
	}

	return sum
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
