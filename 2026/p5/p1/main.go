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

func press(button string, initial string) string {
	b := button[1 : len(button)-1]
	if len(b) == 1 {
		return a(initial, b)
	}
	if b[0] == '*' {
		return starA(initial, b[1:])
	}
	if b[0] == '/' {
		return divideA(initial, b[1:])
	}
	if b == "oct" {
		return octal(initial)
	}
	if b == "bksp" {
		return bksp(initial)
	}
	return aToB(initial, string(b[0]), string(b[3]))
}

func solve(lines []string) any {
	numbers := make(map[string]string)
	initial := "0"
	for i := range lines {
		initial = "0"
		button := lines[i]
		initial = press(button, initial)
		numbers[initial] = button
		for j := range lines {
			initial = "0"
			initial = press(lines[i], initial)
			initial = press(lines[j], initial)
			numbers[initial] = lines[i] + lines[j]
			for k := range lines {
				initial = "0"
				initial = press(lines[i], initial)
				initial = press(lines[j], initial)
				initial = press(lines[k], initial)
				numbers[initial] = lines[i] + lines[j] + lines[k]
			}
		}
	}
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
	fmt.Printf("Part 1 (%s): %v\n", filepath.Base(path), result)
}
