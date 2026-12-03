package main

import (
	"fmt"
	"os"
	"path/filepath"
	"sort"
	"strconv"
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

func solve(lines []string) any {
	idsmap := make(map[int]int)
	for i := range lines {
		id, err := strconv.Atoi(lines[i])
		if err != nil {
			fmt.Println("Error:", err)
		}
		idsmap[id]++
	}

	type kv struct {
		Key   int
		Value int
	}

	sol := []kv{}
	for k, v := range idsmap {
		sol = append(sol, kv{
			Key:   k,
			Value: v,
		})
	}

	sort.Slice(sol, func(i, j int) bool {
		return sol[i].Value > sol[j].Value
	})

	i := 0
	highestNumCount := 3
	ret := 1
	for {
		if i >= highestNumCount {
			break
		}
		if i > 0 {
			if sol[i-1] == sol[i] {
				i++
				continue
			}
		}
		ret = ret * sol[i].Key
		i++
	}

	return ret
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
