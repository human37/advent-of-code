package main

import (
	"fmt"
	"os"
	"path/filepath"
	"slices"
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

func print(drawOrder []string, boards [][][]string) {
	fmt.Println("draw_order: ", drawOrder)
	for _, board := range boards {
		printBoard(board)
		fmt.Println("")
	}
}

func printBoard(board [][]string) {
	for _, row := range board {
		fmt.Println(row)
	}
	fmt.Println("")
}

func findBingo(drawn []string, board [][]string) bool {
	if len(drawn) < 5 {
		return false
	}
	for _, row := range board {
		mc := 0
		for _, number := range row {
			if slices.Contains(drawn, number) {
				mc++
			}
		}
		if mc == 5 {
			return true
		}
	}
	for rowIndex, row := range board {
		mc := 0
		for colIndex := range row {
			if slices.Contains(drawn, board[rowIndex][colIndex]) {
				mc++
			}
		}
		if mc == 5 {
			return true
		}
	}
	return false
}

func winningScore(drawn []string, board [][]string) int {
	justCalledNumber, _ := strconv.Atoi(drawn[len(drawn)-1])
	sum := 0
	for _, row := range board {
		for _, num := range row {
			if !slices.Contains(drawn, num) {
				numInt, _ := strconv.Atoi(num)
				sum += numInt
			}
		}
	}
	return sum * justCalledNumber
}

func solve(lines []string) any {
	drawOrder := strings.Split(lines[0], ",")
	boards := [][][]string{}

	board := [][]string{}
	for _, v := range lines[1:] {
		if v == "" || v == "\n" {
			boards = append(boards, board)
			board = [][]string{}
		} else {
			board = append(board, strings.Split(v, " "))
		}
	}
	boards = append(boards, board)

	for i := range drawOrder {
		for _, board := range boards {
			if findBingo(drawOrder[:i], board) {
				fmt.Println("winning board")
				printBoard(board)
				return winningScore(drawOrder[:i], board)
			}
		}
	}
	return nil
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
