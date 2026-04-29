import argparse
import json

import ss_function as ss_f


CANDIDATES = ["Alice", "Bob", "Charles", "Douglas"]


def main():
    parser = argparse.ArgumentParser(description="Recover vote totals from two summed Shamir shares.")
    parser.add_argument("--students", nargs=2, type=int, default=[2, 3], help="用于重构的两个学生 id")
    args = parser.parse_args()

    summed_shares = []
    for student_id in args.students:
        filename = f"d_{student_id}.json"
        with open(filename, "r", encoding="utf-8") as f:
            summed_shares.append(json.load(f))

    totals = []
    for candidate_index in range(len(CANDIDATES)):
        ys = [share[candidate_index] for share in summed_shares]
        totals.append(ss_f.reconstruct_secret(args.students, ys))

    print("计票结果：")
    for candidate, total in zip(CANDIDATES, totals):
        print(f"{candidate}: {total} 票，平均投票值 {total / 3:.3f}")


if __name__ == "__main__":
    main()
