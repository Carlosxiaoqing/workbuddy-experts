# 拍照、试卷和课件转互动答题 · 1.2.0 验收

## 从归档包复测

在仓库根目录运行。使用 Python 3.10+ 和[测试依赖](requirements.txt)。`PAPER_TEST_FONT` 指向本地有权使用、可嵌入的中文 TrueType 字体。OCR 检查需要本机 Tesseract 和 chi_sim、eng 语言包，如有需要将 `TESSDATA_PREFIX` 设为语言文件目录。不设置 `TEST_PAPER_OCR` 时跳过两项 OCR。

```sh
export PAPER_TEST_FONT="/System/Library/Fonts/Supplemental/Arial Unicode.ttf"
python -IB tools/decks/test_workflows.py Teaching
python -IB tools/qa/lesson-plan-deck/test_practice.py
TEST_PAPER_OCR=1 python -IB tools/qa/lesson-plan-deck/test_paper.py
```

- 制作课件 8 项。核对页码、讲者备注、时间、练习与讲评分离、语文教案和无效输入。原[四年级数学课件](教案转课件.pptx)共 9 页，40 分钟。第 4 页两条分数带涂色等长。第 5、7 页出题，第 6、8 页讲评。备注含答案。
- 从已有课件出新题 14 项。用数学和语文课件验证文字、表格和组合形状取材。排除隐藏页、备注、隐藏元素、画布外文本和纯图片。核查引文错页、无依据、答案缺失、重复选项、疑似泄题、标记转义和拒绝覆盖。
- 原题转网页 41 项。覆盖文字与扫描 PDF、照片、Word、PPTX、粘贴和带起始段落号的在线文档摘录。检查题号、答案和小数的对应关系、正误选项顺序、学生版数据隔离、个人作答标记、图示缺失、错用复核稿和 OCR 流程。合成图的已知排版文本作为校对依据，不能据此推断实际照片准确率。

## 科学试卷演示

在可信位置解压[归档包](../../../experts/lesson-plan-deck/README.md)。下面的 `SKILL` 和 `PAPER_TEST_FONT` 指向解压后的内置技能和本机字体，输出目录须尚未使用。

```sh
export SKILL="/绝对路径/lesson-plan-deck/skills/lesson-core"
python -IB tools/qa/lesson-plan-deck/sample_papers.py --font "$PAPER_TEST_FONT" --science "$SKILL/references/science.txt" --out 示例材料
python -IB "$SKILL/scripts/paper.py" --source 示例材料/科学试卷.pdf --title 水的变化 --student-web --out 科学答题
python -IB "$SKILL/scripts/paper.py" --source 示例材料/语文试卷.docx --out 语文答题
python -IB "$SKILL/scripts/paper.py" --source 示例材料/在线文档摘录_从第21段开始.txt --online --start 21 --out 阅读答题
python -IB "$SKILL/scripts/paper.py" --source 示例材料/计算题_模拟拍照.jpg --ocr --draft 拍照初稿.json
```

1. 科学卷的原题号为 7、9、12、15，分别在第 1、1、2、2 页。打开含答案的教师投屏版。第 7 题选 B，第 9 题选 AC，第 12 题对照参考答案后选「已经掌握」，第 15 题选 A。本轮应为 2 / 3，15 题单列待核。重练错题时只有第 7 题。
2. 独立的「学生自主答题（无答案）.html」不携带任何题目的答案、讲评或来源字段。四题均只练习，不计分。学生练习卷没有脚本。分享前仍要检查题干和选项本身有无答案提示。教师投屏版会携带答案，不能把整个结果文件夹发给学生。
3. 英语阅读应引用在线文档第 22、24 段，答案见第 27 段。这里从本地模拟连续摘录开始，未调用在线账户。
4. 拍照初稿对照原图逐字校正，保留原件指纹和来源，逐页修改 `lines`。复核完成后另存 JSON，设置 `checked` 为 `true`。用同一 `--source` 配合 `--review 逐字核对稿.json --out 计算题` 导出。原题 31 和 33 有答案，32 缺答案，不能自动判分。实测初稿可能误识乘号和中文，未核对时不能直接发卷。

## 原数学演示与网页复测

```sh
python -IB "$SKILL/scripts/lesson.py" --demo --out 分数示范.pptx
python -IB "$SKILL/scripts/practice.py" --deck 分数示范.pptx --quiz "$SKILL/references/quiz.json" --out 分数练习
node tools/qa/lesson-plan-deck/test_quiz.cjs 分数练习
node tools/qa/lesson-plan-deck/test_paper_web.cjs 科学答题
```

浏览器两项检查单列，不计入前 63 项。使用 Node.js、Playwright 和独立无界面 Chromium。可用 `QUIZ_BROWSER` 指定本机浏览器可执行文件，`QUIZ_CAPTURE` 指定已建好的截图目录。数学示例的学生卷和教师讲评在本机 Chrome 打印预览中各为一页 A4。教师版按题序引用原课件第 3、4、8、6 页。

## 核对边界

脚本核实题号、原句和页段。教师仍须检查题意、答案、附图、公式和难度。长文本可能换页或滚动。课堂共用一台设备作答，刷新后清空本轮进度，无成绩同步。用户授权后由宿主只读在线正文，脚本本身离线。不会自动托管或公开分享。尚未用真实课堂、真实用户照片或 Windows Office 复测。

## WorkBuddy 客户端解包演示 · 2026-12-26

WorkBuddy 客户端运行解包脚本，合成演示通过。原生导入与召唤未验证。电子题保留 7、9、12、15 题，学生自练页不含答案。第 15 题未附答案，不计分。

[产物验收](../../candidates/workbuddy/试用验收.md) · [企业版提审记录](../../maintenance/review-20261226.md)
