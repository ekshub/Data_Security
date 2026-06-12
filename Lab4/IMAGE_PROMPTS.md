# Lab4 非截图类图片 AI 绘图提示词

以下提示词用于生成报告中的 3 张原理/流程图。统一要求：不要绘制标题，不要绘制底部总结框，不要画表格，不要加入大段文字说明；图片只承担“展示结构或流程”的功能，正文中的解释由报告文字完成。

## `p1-fhope-principle.png`

```text
Create a clean, minimal, top-tier research-paper style conceptual diagram comparing deterministic OPE and FH-OPE frequency hiding. Use a pure white background, precise vector-like geometry, thin dark-gray strokes, muted blue plaintext blocks, muted red for one deterministic hotspot, and muted teal for one FH-OPE adjacent-encoding interval. The figure should look like a polished computer-security conference figure, not a classroom sketch.

Overall layout: Draw two separate panels side by side with a very light vertical divider. The left panel shows deterministic OPE; the right panel shows FH-OPE. Do not write panel titles. Use the same geometry in both panels. Keep large whitespace around all objects.

Coordinate-style layout for each panel: Place exactly three plaintext blocks in a vertical column at the left side of the panel, centered at top, middle, and bottom. Each block is a small rounded rectangle containing only "40". Place the ciphertext order axis on the right side of the panel, horizontally centered, starting well to the right of the plaintext blocks. The axis must not pass through or touch any plaintext block. Leave a clear blank gap between the plaintext blocks and the first tick of the axis.

Ciphertext axis design: Each panel has one short horizontal axis line with exactly five tick marks and a small arrowhead at the far right end. The axis begins at the first tick mark, not at the plaintext blocks. The axis line must be behind no arrows and must not overlap any Chinese label. Do not draw a long line from the plaintext column to the axis. Tick marks have no numeric labels.

Left panel content: On the deterministic OPE panel, highlight only the middle tick mark with a small muted red vertical mark or dot. Draw three arrows from the three plaintext blocks to this same red middle tick. This should visually show three equal plaintexts collapsing to one ciphertext position.

Right panel content: On the FH-OPE panel, highlight the three central adjacent tick marks with a very light teal rounded rectangle placed behind the tick marks. Draw three arrows from the plaintext blocks to three different adjacent tick marks inside that teal interval: top plaintext block to the left highlighted tick, middle plaintext block to the middle highlighted tick, bottom plaintext block to the right highlighted tick.

Arrow instructions: Use exactly three arrows per panel. Every arrow starts at the right edge center of one plaintext block. Every arrow ends with its arrowhead touching the target tick mark. Arrows are smooth shallow Bezier curves, thin dark gray, same stroke width, small filled arrowheads. No arrow may run along the ciphertext axis. No arrow may cross another arrow. No arrow may cross through a plaintext block or text label. In the deterministic panel, three arrows converge gracefully to the same red tick from three different vertical angles. In the FH-OPE panel, three arrows fan out gently to adjacent ticks without crossing.

Text rules: All text inside the diagram must be Simplified Chinese. Use only these labels: "明文", "密文顺序", "频率集中", "相邻编码". Put "明文" above each plaintext column. Put "密文顺序" above each ciphertext axis. Put "频率集中" close to the red hotspot but not below the arrows. Put "相邻编码" close to the teal interval but not below the arrows. Do not include any other text.

Strict exclusions: Do not include a title, subtitle, legend, table, bottom summary box, paragraph text, formulas, decorative icons, gradients, shadows, 3D effects, dense tick labels, or extra colored backgrounds. Do not show values 10, 20, 30, 50, 60, 70, 80. Do not draw more than three plaintext blocks per panel. Do not draw more than five ticks on each ciphertext axis. Do not draw a horizontal line connecting a plaintext block directly to the axis.
```

## `p2-encoding-tree.png`

```text
Create a clean vector-style technical diagram of a mutable FH-OPE encoding tree. Use a white background, thin dark-gray strokes, muted blue for normal leaves, muted teal for repeated-value leaves, and a small amount of orange only to highlight filled capacity.

Show a shallow tree with a root node at the top, internal routing nodes in the middle, and ordered leaf nodes at the bottom. The leaf nodes should be arranged left to right by plaintext order: 5, 10, 25, 42, 42, 42, 42, 60, 90. The repeated 42 leaves should be adjacent and visually grouped by proximity or a light translucent band. All text inside the diagram must be in Simplified Chinese. Each leaf should contain only compact information: a small plaintext value and a short Chinese label such as "标签400", "标签500", "标签600", "标签700". Add tiny slot marks inside each leaf to suggest capacity and occupied serials, without writing long serial lists.

Arrow and edge instructions: Use tree edges rather than free-floating arrows. Draw one root node centered at the top. Draw two or three internal routing nodes below it. Each edge should start at the bottom center of a parent node and end at the top center of a child node. Edges should be thin dark-gray straight or gently curved lines, with no arrowheads on tree edges. From the lowest internal routing layer, draw edges downward to the ordered leaf nodes; each leaf should receive exactly one incoming edge at its top center. Keep edges symmetric and avoid crossing. If a light translucent band groups the repeated 42 leaves, the tree edges should still terminate at each individual 42 leaf, not at the band. Do not draw arrows between sibling leaves; the left-to-right order should be shown by placement only.

Do not include a title, subtitle, bottom summary box, table, long annotations, or explanatory paragraphs. The figure should clearly communicate that one plaintext value can occupy multiple adjacent leaves while the overall leaf order is preserved.
```

## `p3-split-update-flow.png`

```text
Create a polished top-tier computer-security conference style infographic showing the FH-OPE leaf split and ciphertext update workflow. Use a clean white background, soft card containers, precise vector-like lines, subtle rounded corners, muted blue for client-side search/split, muted teal for relabel/update, and a small amount of muted orange for changed labels. The design should look elegant, modern, and publication-ready, similar to a refined technical process figure.

Overall layout: Draw five vertical rounded cards arranged left to right with equal spacing. Each card has a small numbered circle in the upper-left corner and a short Chinese stage name beside it. Connect the five cards with horizontal arrows between card centers. Do not draw a large title. Do not draw a bottom summary box. Keep the cards airy, with icons and diagrams centered inside each card.

The five card titles must be:
1. "定位目标叶"
2. "溢出分裂"
3. "重标号"
4. "生成更新"
5. "刷新旧密文"

Card 1 content: Show a tiny encoding tree icon with a highlighted target leaf. The new plaintext value is "48". The target leaf contains exactly two values "37" and "42". Add a short blue curved arrow from a small "48" chip toward the target leaf. Use the short labels "新值" and "目标叶". Do not show any other plaintext values except small context leaves such as "15" and "27".

Card 2 content: Show the overflow and split. At the top of the card, show one dashed highlighted leaf containing exactly "37, 42, 48" to indicate temporary overflow after insertion. Below it, split this leaf into two child leaves: left child leaf contains "37, 42"; right child leaf contains "48". Use two graceful fork arrows from the overflow leaf to the two child leaves. Label the children "左子叶" and "右子叶". Do not introduce value "55" or any value that was not shown before.

Card 3 content: Show relabeling while preserving order. Use a compact ordered leaf chain with leaves "15", "27", "37", "42", "48". Under the chain, show old and new label chips, for example "L3" arrow to "L4" and "L4" arrow to "L5". Use orange arrows only for label changes and a small teal horizontal arrow labeled "顺序保持". Keep all text short.

Card 4 content: Show the client update package. Use a clean client/update-module icon above a compact mapping box. The mapping box must contain ciphertext-style entries only, never plaintext. Use entries like "L3,s5 → L4,s5", "L3,s6 → L4,s6", "L4,s9 → L5,s9", and "... → ...". Label the box "更新包" and the outgoing arrow "发送服务器". Do not write plaintext numbers such as 37, 42, or 48 in this card.

Card 5 content: Show the server refreshing old ciphertexts. Use a stylized server database cylinder or storage icon. Inside or beside it, show two compact columns labeled "旧密文" and "新密文". The entries must be ciphertext-style entries only, such as "L3,s5" and "L4,s5". Add a circular refresh arrow and a check mark labeled "完成更新". Do not show plaintext values on the server side.

Arrow instructions: Main arrows between cards must be horizontal, starting at the right edge center of one card and ending at the left edge center of the next card, with small filled arrowheads. Internal arrows should be smooth and sparse. In Card 2, the split arrows start at the bottom center of the overflow leaf and end at the top centers of the two child leaves. In Card 3, relabel arrows start at old label chips and end at new label chips. In Card 4, the send arrow starts at the bottom center of the update package and points downward to a small cloud/server-upload icon. In Card 5, the refresh arrow should be circular around the center of the storage icon. No arrow may cross text.

Text rules: All text inside the diagram must be Simplified Chinese except compact ciphertext tokens such as "L3,s5". Use short labels only. Avoid paragraphs. Avoid formulas. Avoid tables with many rows. Do not include English labels like "serial", "label", "client", or "server"; use Chinese labels instead.

Strict logic constraints: The inserted value is 48. The target leaf before insertion is [37, 42]. The temporary overflow leaf is [37, 42, 48]. The split result is [37, 42] and [48]. The value 55 must not appear anywhere. The server must never display plaintext values; it only displays ciphertext labels and sequence identifiers such as L3,s5. The figure should communicate that the client updates the encoding tree and sends ciphertext update mappings to the server.
```
