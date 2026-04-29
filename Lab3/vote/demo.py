import json
from pathlib import Path

import ss_function as ss_f


CANDIDATES = ["Alice", "Bob", "Charles", "Douglas"]
VOTES = {
    1: [1, 0, 0, 0],
    2: [0, 1, 0, 0],
    3: [1, 0, 0, 0],
}


def cleanup():
    for pattern in ("student_*_*.json", "d_*.json"):
        for path in Path(".").glob(pattern):
            path.unlink()


def main():
    cleanup()
    print(f"模数 p：{ss_f.P}")
    print("原始投票：")
    for student_id, vote in VOTES.items():
        print(f"Student_{student_id}: {dict(zip(CANDIDATES, vote))}")

    receiver_shares = {receiver_id: [] for receiver_id in range(1, 4)}
    for owner_id, vote in VOTES.items():
        per_receiver = {receiver_id: [] for receiver_id in range(1, 4)}
        for candidate, secret in zip(CANDIDATES, vote):
            shares = ss_f.share_secret(secret, threshold=2, n=3, name=f"_{owner_id}_{candidate}")
            for receiver_id, share_y in enumerate(shares, start=1):
                per_receiver[receiver_id].append(share_y)

        for receiver_id, shares in per_receiver.items():
            with open(f"student_{owner_id}_{receiver_id}.json", "w", encoding="utf-8") as f:
                json.dump(shares, f, ensure_ascii=False)

    for receiver_id in range(1, 4):
        data = []
        for owner_id in range(1, 4):
            with open(f"student_{owner_id}_{receiver_id}.json", "r", encoding="utf-8") as f:
                data.append(json.load(f))
        d = ss_f.sum_vectors(data)
        receiver_shares[receiver_id] = d
        with open(f"d_{receiver_id}.json", "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False)

    print("各学生持有的求和份额：")
    for receiver_id, share in receiver_shares.items():
        print(f"d_{receiver_id}: {share}")

    totals = []
    used_students = [2, 3]
    for candidate_index in range(len(CANDIDATES)):
        ys = [receiver_shares[student_id][candidate_index] for student_id in used_students]
        totals.append(ss_f.reconstruct_secret(used_students, ys))

    print("使用 Student_2 和 Student_3 的求和份额重构得到：")
    for candidate, total in zip(CANDIDATES, totals):
        print(f"{candidate}: {total} 票，平均投票值 {total / 3:.3f}")


if __name__ == "__main__":
    main()
