import json

import ss_function as ss_f


CANDIDATES = ["Alice", "Bob", "Charles", "Douglas"]
SHARE_X = [1, 2, 3]


def parse_vote(text: str):
    text = text.strip()
    if text in CANDIDATES:
        return [1 if candidate == text else 0 for candidate in CANDIDATES]

    values = [int(item.strip()) for item in text.split(",")]
    if len(values) != len(CANDIDATES):
        raise ValueError("投票向量长度必须为 4")
    if any(value not in (0, 1) for value in values):
        raise ValueError("投票值只能为 0 或 1")
    return values


def main():
    print(f"模数 p：{ss_f.P}")
    student_id = int(input("请输入参与方 id: "))
    vote_text = input("请输入投票对象(Alice/Bob/Charles/Douglas)或投票向量(如 1,0,0,0): ")
    vote = parse_vote(vote_text)

    print(f"Student_{student_id} 的投票向量：{dict(zip(CANDIDATES, vote))}")
    receiver_shares = {str(i): [] for i in SHARE_X}

    for index, secret in enumerate(vote):
        shares_y = ss_f.share_secret(secret, threshold=2, n=3, name=f"_{student_id}_{CANDIDATES[index]}")
        print(f"{CANDIDATES[index]} 的秘密份额：")
        for receiver_id, share_y in zip(SHARE_X, shares_y):
            print(f"({receiver_id}, {share_y})")
            receiver_shares[str(receiver_id)].append(share_y)

    for receiver_id in SHARE_X:
        filename = f"student_{student_id}_{receiver_id}.json"
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(receiver_shares[str(receiver_id)], f, ensure_ascii=False)
        print(f"已写入 {filename}")


if __name__ == "__main__":
    main()
