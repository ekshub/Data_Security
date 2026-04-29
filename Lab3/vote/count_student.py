import json

import ss_function as ss_f


def main():
    student_id = int(input("请输入参与方 id: "))
    data = []

    for owner_id in range(1, 4):
        filename = f"student_{owner_id}_{student_id}.json"
        with open(filename, "r", encoding="utf-8") as f:
            data.append(json.load(f))

    d = ss_f.sum_vectors(data)
    output = f"d_{student_id}.json"
    with open(output, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)

    print(f"Student_{student_id} 的求和份额为：{d}")
    print(f"已写入 {output}")


if __name__ == "__main__":
    main()
