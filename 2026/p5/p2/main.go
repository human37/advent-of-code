package main

import (
	"fmt"
	"os"
	"path/filepath"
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
	return strings.Split(trimmed, " "), nil
}

func a(value string, a string) string {
	if value == "0" {
		return a
	}
	return fmt.Sprintf("%s%s", value, a)
}

func starA(value string, a string) string {
	if value == "0" {
		return "0"
	}
	v, _ := strconv.Atoi(value)
	f, _ := strconv.Atoi(a)
	return fmt.Sprint(v * f)
}

func divideA(value string, a string) string {
	if value == "0" {
		return "0"
	}
	v, _ := strconv.Atoi(value)
	f, _ := strconv.Atoi(a)
	return fmt.Sprint(v / f)
}

func aToB(value string, a string, b string) string {
	return strings.ReplaceAll(value, a, b)
}

func octal(value string) string {
	v, _ := strconv.Atoi(value)
	return fmt.Sprintf("%o", v)
}

func bksp(value string) string {
	l := len(value)
	if l == 1 {
		return "0"
	}
	return value[:l-1]
}

func press(button string, initial string) (string, bool) {
	b := button[1 : len(button)-1]
	r := ""
	if len(b) == 1 {
		r = a(initial, b)
	} else if b[0] == '*' {
		r = starA(initial, b[1:])
	} else if b[0] == '/' {
		r = divideA(initial, b[1:])
	} else if b == "oct" {
		r = octal(initial)
	} else if b == "bksp" {
		r = bksp(initial)
	} else {
		r = aToB(initial, string(b[0]), string(b[3]))
	}
	if len(r) > 4 {
		return initial, true
	}
	return r, false
}

func pressAll(numbers map[string]string, buttons []string, initial string) {
	if _, exists := numbers[initial]; exists {
		return
	}
	for i := range buttons {
		r, done := press(buttons[i], initial)
		if done {
			numbers[r] = "visited"
		} else {
			numbers[initial] = "visited"
			pressAll(numbers, buttons, r)
		}
	}
}

func solve(lines []string) any {
	numbers := make(map[string]string)
	initial := "0"
	pressAll(numbers, lines, initial)

	sum := 0
	for key := range numbers {
		v, _ := strconv.Atoi(key)
		sum += v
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
	fmt.Printf("Part 2 (%s): %v\n", filepath.Base(path), result)
}
