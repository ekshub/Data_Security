# Lab4 WSL 分段截图命令

以下命令在 WSL/Linux 终端中运行。

先进入实验目录：

```bash
cd /mnt/d/document/CS/Data_Security/Lab4
```

先生成完整输出文件：

```bash
python3 client.py > client_output.txt
python3 explore_capacity.py > capacity_output.txt
```

## `p4-main-output-start.png`

展示初始插入和首次插入 `42` 后的标签更新。

```bash
sed -n '1,38p' client_output.txt
```

## `p5-first-split.png`

展示第一次同值叶分裂、旧密文更新和等值 token 扩张。

```bash
sed -n '50,77p' client_output.txt
```

## `p6-final-tree.png`

展示最终编码树。

```bash
sed -n '204,215p' client_output.txt
```

## `p7-query-decrypt.png`

展示最终密文排序、范围查询和解密校验。

```bash
sed -n '216,$p' client_output.txt
```

## `p8-capacity-output.png`

展示叶容量敏感性探索实验。

```bash
cat capacity_output.txt
```

## 一次性复制版

```bash
cd /mnt/d/document/CS/Data_Security/Lab4
python3 client.py > client_output.txt
python3 explore_capacity.py > capacity_output.txt

sed -n '1,38p' client_output.txt
sed -n '50,77p' client_output.txt
sed -n '204,215p' client_output.txt
sed -n '216,$p' client_output.txt
cat capacity_output.txt
```
