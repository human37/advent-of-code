package main

import (
	"fmt"
	"math"
	"os"
	"path/filepath"
	"strconv"
	"strings"
)

type Line struct {
	StartX int
	StartY int
	EndX   int
	EndY   int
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

func parseInput(path string) ([]Line, error) {
	raw, err := os.ReadFile(path)
	if err != nil {
		return nil, err
	}
	trimmed := strings.TrimRight(string(raw), "\r\n")
	if trimmed == "" {
		return nil, nil
	}
	inputs := strings.Split(trimmed, "\n")
	lines := []Line{}
	for _, line := range inputs {
		parts := strings.Split(line, " -> ")
		start := strings.Split(parts[0], ",")
		end := strings.Split(parts[1], ",")
		startX, _ := strconv.Atoi(start[0])
		startY, _ := strconv.Atoi(start[1])
		endX, _ := strconv.Atoi(end[0])
		endY, _ := strconv.Atoi(end[1])
		l := Line{
			StartX: startX,
			StartY: startY,
			EndX:   endX,
			EndY:   endY,
		}
		lines = append(lines, l)
	}
	return lines, nil
}

func mapLines(lines []Line) map[string]int {
	lineMap := make(map[string]int)
	for _, line := range lines {
		if line.StartX == line.EndX {
			// vertical
			length := line.EndY - line.StartY
			startY := line.StartY
			for {
				if length > 0 {
					setCoordinate(line.StartX, startY, lineMap)
					length--
					startY++
				} else if length < 0 {
					setCoordinate(line.StartX, startY, lineMap)
					length++
					startY--
				} else {
					setCoordinate(line.StartX, line.EndY, lineMap)
					break
				}
			}
		}
		if line.StartY == line.EndY {
			// horizontal
			length := line.EndX - line.StartX
			startX := line.StartX
			for {
				if length > 0 {
					setCoordinate(startX, line.StartY, lineMap)
					length--
					startX++
				} else if length < 0 {
					setCoordinate(startX, line.StartY, lineMap)
					length++
					startX--
				} else {
					setCoordinate(line.EndX, line.EndY, lineMap)
					break
				}
			}
		}

		if line.StartY != line.EndY && line.StartX != line.EndX {
			// diagnal
			length := diagnalLen(line) + 1
			startX := line.StartX
			startY := line.StartY
			for {
				if length > 0 {
					setCoordinate(startX, startY, lineMap)
					length--
					if startX == line.EndX && startY == line.EndY {
						break
					}
					if line.EndX-startX > 0 {
						startX++
					} else {
						startX--
					}
					if line.EndY-startY > 0 {
						startY++
					} else {
						startY--
					}
				} else {
					break
				}
			}
		}
	}

	return lineMap
}

func setCoordinate(x int, y int, lineMap map[string]int) {
	key := strconv.Itoa(x) + "," + strconv.Itoa(y)
	val := lineMap[key] + 1
	lineMap[key] = val
}

func abs(x int) int {
	if x < 0 {
		return -x
	}
	return x
}

func diagnalLen(line Line) int {
	a := abs(line.EndX - line.StartX)
	b := abs(line.EndY - line.StartY)
	c := a*a + b*b
	return int(math.Sqrt(float64(c)))
}

func solve(lines []Line) any {
	lineMap := mapLines(lines)
	overlaps := 0
	for _, value := range lineMap {
		if value >= 2 {
			overlaps++
		}
	}
	return overlaps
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
