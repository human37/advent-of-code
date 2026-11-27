input_file = "input.txt"
answer = 0


# You're going to want to take the 
# biggest possible number each time
# (as long as there's enough numbers remaining on the right). 
# If there's multiple copies of that number, 
# what would be the safest one to pick?

def parse_input():
    input = []
    with open(input_file) as f:
        for line in f:
            input.append(line.strip())
    return input

def solution_p1(input):
    global answer
    for bank in input:
        print("bank:", bank)
        stack = decreasing_monotonic_stack(bank)
        print("monotonic stack:", stack)
        print("stack size:", len(stack))

def decreasing_monotonic_stack(input):
    stack = [] 
    for num in input:
        while stack and stack[-1] < int(num):
            stack.pop()
        stack.append(int(num))
    return stack 


def main():
    input = parse_input()
    solution_p1(input)



if __name__ == "__main__":
    main()


























