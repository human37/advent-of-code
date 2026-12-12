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

func setNode(id string, cons []string, nodes map[string][]string) {
	if cur, ok := nodes[id]; ok {
		cur = append(cur, cons...)
		nodes[id] = cur
	} else {
		nodes[id] = cons
	}
}

func parseNodes(lines []string) map[string][]string {
	ret := make(map[string][]string)
	for i := range lines {
		val := strings.Split(lines[i], "-")
		id, cons := val[0], strings.Split(val[1], ",")
		setNode(id, cons, ret)
		for c := range cons {
			setNode(cons[c], []string{id}, ret)
		}
	}
	return ret
}

func findCenter(nodes map[string][]string) string {
	edges := map[string][]string{}
	for id, conns := range nodes {
		if len(conns) <= 2 {
			edges[id] = conns
		}
	}

	cl := edges
	for len(nodes) > 1 {
		nl := map[string][]string{}
		for id, cons := range nodes {
			if _, ok := cl[id]; ok {
				delete(nodes, id)
				for _, c := range cons {
					if _, ok := cl[c]; !ok {
						nl[c] = nodes[c]
					}
				}
			}
		}
		cl = nl
	}

	ret := ""
	for k := range nodes {
		ret = k
	}

	return ret
}

func solve(lines []string) any {
	nodes := parseNodes(lines)
	return findCenter(nodes)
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
