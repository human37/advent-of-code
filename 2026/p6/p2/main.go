package main

import (
	"fmt"
	"os"
	"path/filepath"
	"strings"
)

type Coordinate struct {
	x, y int
}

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

func equals(a Coordinate, b Coordinate) bool {
	return a.x == b.x && a.y == b.y
}

func shift(p Coordinate, dx int, dy int) Coordinate {
	return Coordinate{p.x + dx, p.y + dy}
}

func transform(p Coordinate, dir int) Coordinate {
	switch dir {
	case 0:
		return Coordinate{p.x, p.y}
	case 1:
		return Coordinate{-p.y, p.x}
	case 2:
		return Coordinate{-p.x, -p.y}
	case 3:
		return Coordinate{p.y, -p.x}
	case 4:
		return Coordinate{-p.x, p.y}
	case 5:
		return Coordinate{-p.y, -p.x}
	case 6:
		return Coordinate{p.x, -p.y}
	case 7:
		return Coordinate{p.y, p.x}
	default:
		return Coordinate{x: 0, y: 0}
	}
}

/*
The light with ID 1 goes at coordinates 47,30.
The light with ID 2 goes at coordinates 29,59.
The light with ID 3 goes at coordinates 56,35.
*/
func plotAndReturnCoordinate(nodes map[string][]string, id string) Coordinate {
	p := make(map[string]Coordinate)
	corner := ""
	for id, conns := range nodes {
		if len(conns) == 2 {
			corner = id
			break
		}
	}

	p[corner] = Coordinate{x: 0, y: 0}
	i := 2
	c := nodes[corner][0]
	p[c] = Coordinate{x: 0, y: 1}
	for len(nodes[c]) != 2 {
		for _, conn := range nodes[c] {
			if _, exists := p[conn]; !exists && len(nodes[conn]) < 4 {
				p[conn] = Coordinate{x: 0, y: i}
				c = conn
				i++
				break
			}
		}
	}

	var prevCol []string
	for id := range p {
		prevCol = append(prevCol, id)
	}

	x := 1
	for len(p) != len(nodes) {
		var currCol []string
		for _, id := range prevCol {
			for _, conn := range nodes[id] {
				if _, exists := p[conn]; !exists {
					p[conn] = Coordinate{x: x, y: p[id].y}
					currCol = append(currCol, conn)
				}
			}
		}
		prevCol = currCol
		x++
	}

	l1 := Coordinate{x: 47, y: 30}
	// l1 := Coordinate{x: 11, y: 20}
	l2 := Coordinate{x: 29, y: 59}
	// l2 := Coordinate{x: 10, y: 22}
	l3 := Coordinate{x: 56, y: 35}
	// l3 := Coordinate{x: 12, y: 20}

	for t := 0; t < 8; t++ {

		t1c1 := transform(p["1"], t)
		t2c2 := transform(p["2"], t)
		t3c3 := transform(p["3"], t)

		dx := l1.x - t1c1.x
		dy := l1.y - t1c1.y

		c1 := shift(t1c1, dx, dy)
		c2 := shift(t2c2, dx, dy)
		c3 := shift(t3c3, dx, dy)
		if equals(c1, l1) && equals(c2, l2) && equals(c3, l3) {
			return shift(transform(p[id], t), dx, dy)
		}
	}
	fmt.Println("No matches")
	return l1
}

func solve(lines []string) any {
	nodes := parseNodes(lines)
	return plotAndReturnCoordinate(nodes, "2026")
}

func main() {
	path := getInputPath()
	lines, err := parseInput(path)
	if err != nil {
		fmt.Fprintf(os.Stderr, "error reading %s: %v\n", path, err)
		os.Exit(1)
	}
	result := solve(lines)
	fmt.Printf("Part 2 (%s): %v\n", filepath.Base(path), result)
}
