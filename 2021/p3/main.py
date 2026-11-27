def main():
    diagnostic_report = {}
    report_size = 0
    with open("input.txt") as f:
        for line in f.readlines():
            line = line.strip()
            for i, char in enumerate(line):
                diagnostic_report[i] = diagnostic_report.get(i, 0) + int(char)
                print(i, char)
            report_size += 1

    gamma = ""
    for i in diagnostic_report.keys():
        gamma += most_common(diagnostic_report[i], report_size)
    print("gamma:", int(gamma, 2))


    epsilon = ""
    for i in diagnostic_report.keys():
        epsilon += least_common(diagnostic_report[i], report_size)
    print("epsilon:", int(epsilon, 2))

    print("power consumption of the submarine:", int(epsilon,2) * int(gamma,2))


def most_common(position_count, size):
    half = size // 2
    if position_count > half:
        return "1"
    return "0"

def least_common(position_count, size):
    half = size // 2
    if position_count > half:
        return "0"
    return "1"


main();
