# 中国传统占卜术 Claude Code Skills

本项目包含三个基于中国传统术数的 **Claude Code Skills**，可作为 Claude Code 的扩展使用。

## 目录

| Skill | 说明 | 版本 |
|-------|------|------|
| [ziwei-divination](./ziwei-divination/) | **紫微斗数** — 完整命盘排盘与解读，包含十四主星、六吉六煞星、四化系统、十二宫位。支持本命盘、大限十年运、流年运势、合盘匹配、自化检测、来因宫追溯。 | v3.2.0 |
| [qimen-divination](./qimen-divination/) | **奇门遁甲** — 融合铁书生奇门、茅山法奇门和奇门堪舆三大体系。输入公历日期时辰，自动完成四盘排布并给出详细解读与建议。 | v4.0 |
| [xiaoliuren-divination](./xiaoliuren-divination/) | **小六壬占卜** — 基于"月上起日、日上起时、时上定卦"掌诀逻辑起卦，含深度结果解读与独立 GUI 工具。 | v1.0 |

## 使用方式

每个 skill 目录包含一个 `SKILL.md` 文件（技能定义）和一个 `scripts/` 目录（Python 实现脚本）。

将对应 skill 目录添加到 Claude Code 的 skills 路径中即可使用。

## 依赖

- Python 3.x
- 部分 skill 可能需要 `lunarcalendar` 库：`pip install lunarcalendar`

## 许可

本项目仅供学习和研究使用。
