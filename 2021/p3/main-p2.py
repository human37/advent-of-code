def main():
    report = []
    diagnostic_report = {}
    report_size = 0
    with open("input.txt") as f:
        for line in f.readlines():
            line = line.strip()
            report.append(line)
            for i, char in enumerate(line):
                diagnostic_report[i] = diagnostic_report.get(i, 0) + int(char)
            report_size += 1

    gamma = ""
    epsilon = ""
    for i in diagnostic_report.keys():
        gamma += most_common(diagnostic_report[i], report_size)
        epsilon += least_common(diagnostic_report[i], report_size)

    print("gamma:", int(gamma, 2))
    print("epsilon:", int(epsilon, 2))
    print("power consumption of the submarine:", int(epsilon,2) * int(gamma,2))
    print("oxygen_generator_rating:", oxygen_generator_rating(gamma, report))
    print("co2_scrubber_rating:", co2_scrubber_rating(epsilon, report))
    print("life support rating:", oxygen_generator_rating(gamma, report) * co2_scrubber_rating(epsilon, report))


def most_common(position_count, size):
    half = size / 2
    if position_count >= half:
        return "1"
    return "0"

def least_common(position_count, size):
    half = size // 2
    if position_count > half:
        return "0"
    return "1"

def most_common_v2(i, filtered):
    zero_counts = 0
    one_counts = 0
    for item in filtered:
        if item[i] == "1":
            one_counts += 1
        else:
            zero_counts += 1
    if one_counts >= zero_counts:
        return 1
    return 0


def least_common_v2(i, filtered):
    zero_counts = 0
    one_counts = 0
    for item in filtered:
        if item[i] == "1":
            one_counts += 1
        else:
            zero_counts += 1
    if one_counts >= zero_counts:
        return 0
    return 1

def oxygen_generator_rating(gamma, report) :
    filtered = report.copy()
    for i, test in enumerate(gamma):
        common_bit = most_common_v2(i, filtered)
        to_remove = []
        for j, line in enumerate(filtered):
            if int(line[i]) != int(common_bit):
                to_remove.append(line)
        filtered[:] = [x for x in filtered if x not in set(to_remove)]
        if len(filtered) == 1:
            return int(filtered[0], 2)

def co2_scrubber_rating(epsilon, report) :
    filtered = report.copy()
    for i, test in enumerate(epsilon):
        common_bit = least_common_v2(i, filtered)
        to_remove = []
        for j, line in enumerate(filtered):
            if int(line[i]) != int(common_bit):
                to_remove.append(line)
        filtered[:] = [x for x in filtered if x not in set(to_remove)]
        if len(filtered) == 1:
            return int(filtered[0], 2)

main();
