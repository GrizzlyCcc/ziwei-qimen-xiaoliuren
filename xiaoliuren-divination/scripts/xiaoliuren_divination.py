# -*- coding: utf-8 -*-
"""
小六壬占卜工具
基于农历月、日、时三数起卦
"""

import tkinter as tk
from tkinter import font as tkfont
import sys
import os

# ============================================================
# 小六壬核心数据
# ============================================================

# 六宫名称（顺序固定）
PALACES = ["大安", "留连", "速喜", "赤口", "小吉", "空亡"]

# 五行对应
WUXING = {"大安": "木", "留连": "水", "速喜": "火", "赤口": "金", "小吉": "土", "空亡": "土"}

# 颜色对应
COLORS = {"大安": "#4CAF50", "留连": "#607D8B", "速喜": "#F44336", "赤口": "#FF9800", "小吉": "#8BC34A", "空亡": "#9E9E9E"}

# 方位
DIRS = {"大安": "东方", "留连": "北方", "速喜": "南方", "赤口": "西方", "小吉": "西南", "空亡": "东北"}

# 吉凶星级
STARS = {"大安": "★★★", "留连": "★★", "速喜": "★★★", "赤口": "★", "小吉": "★★★", "空亡": "★"}

# ============================================================
# 六宫详细解读
# ============================================================

PALACE_DETAILS = {
    "大安": {
        "属性": "身不动时",
        "吉凶": "大吉",
        "歌诀": "事事昌，求财在坤方，失物去不远，宅舍保安康。行人身未动，病者主无妨。",
        "解读": {
            "综合": "万事安稳，宜静不宜动，事事顺遂，无大波澜。",
            "事业": "守成即可，不宜冒进，稳扎稳打方为上策。",
            "感情": "婚姻稳定，家庭和睦，情感关系趋于平静。",
            "财运": "正财平稳，偏财无望，忌投机取巧。",
            "健康": "无大碍，注意肝胆方面，宜静养休息。",
            "失物": "在家中或原处，易于寻回，仔细回想最后放置地点。",
            "出行": "平安顺利，但暂未动身或出行计划宜稍缓。",
        },
        "建议": "静心守成，不宜急躁，抓住平稳期处理重要事务。",
    },
    "留连": {
        "属性": "卒未归时",
        "吉凶": "凶中带滞",
        "歌诀": "卒未归，求财重迟疑，失物当南寻，官事只宜缓。行人有阻隔，病者受困缠。",
        "解读": {
            "综合": "事有拖延，进退两难，进展迟缓，需耐心等待时机。",
            "事业": "受阻反复，凡事多有阻滞，需耐心等待，不可强求。",
            "感情": "纠缠不清，暧昧不明，关系进展缓慢，不宜急于推进。",
            "财运": "财来财去，难以积存，财务上有拖延或反复之象。",
            "健康": "慢性病缠身，宜调理身体，不可掉以轻心。",
            "失物": "近处可寻，但需时日，往南方仔细搜寻。",
            "出行": "行程受阻或延迟，建议推迟或另择佳期。",
        },
        "建议": "保持耐心，蓄势待发，不宜强求结果，做好充分准备等待时机。",
    },
    "速喜": {
        "属性": "人即至时",
        "吉凶": "中吉（快而不久）",
        "歌诀": "人便至，求财向南宜，失物申午未，逢人路上寻。官事有福德，病者无祸侵。田宅六畜吉，行人有音信。",
        "解读": {
            "综合": "喜事速至，但来去较快，宜抓紧把握时机，见好就收。",
            "事业": "有快速机会出现，抓紧把握，但勿贪久，速战速决。",
            "感情": "一见钟情，来得快去得快，若真心则需慢下来细细经营。",
            "财运": "偏财可期，宜往南方，见好就收，不可贪心恋战。",
            "健康": "突发小恙可速愈，无大碍，稍加休息即可恢复。",
            "失物": "快速可寻，往南方或中午附近（午时、申时、未时方向）寻找。",
            "出行": "顺利愉快，消息速至，出行计划可如期进行。",
        },
        "建议": "乘势而上，速战速决！时机稍纵即逝，宜果断行动，南方为吉方。",
    },
    "赤口": {
        "属性": "官事凶时",
        "吉凶": "大凶",
        "歌诀": "官事凶，失物急去寻，求财向西方，行人有惊忧。六畜多作怪，病者出西方。更须防咒咀，恐怕染瘟疫。",
        "解读": {
            "综合": "口舌是非，凶险争斗，多有不顺，宜守不宜动。",
            "事业": "小人作祟，官非缠身，凡事多有口舌冲突，宜低调行事。",
            "感情": "争吵破裂，难以调和，易生口角，沟通须谨慎。",
            "财运": "破财损财，投资大忌，严防财务纠纷，勿轻信他人。",
            "健康": "突发急症或血光之灾，注意意外伤害，及早就医。",
            "失物": "已遭损毁或难以找回，若能寻则急寻往西方。",
            "出行": "有惊恐惊吓之象，出行须特别注意安全，宜推迟。",
        },
        "建议": "守静避凶，低调行事，远离口舌是非，化解小人，勿轻举妄动。",
    },
    "小吉": {
        "属性": "人来喜时",
        "吉凶": "小吉",
        "歌诀": "人来喜，求财在坤方，失物不用找，婚姻称心怀。行人立便至，交易甚是强。凡事皆和合，病者保安康。",
        "解读": {
            "综合": "小事可成，大事难就，有小助益，事情渐有转机。",
            "事业": "循序渐进，终有小成，合作交易顺利推进。",
            "感情": "桃花渐开，和合之象，人际和谐，单身者有姻缘机。",
            "财运": "小利可得，不宜贪心，往西南坤方求财有收获。",
            "健康": "渐趋好转，宜调养身心，休息充足可完全康复。",
            "失物": "往东方寻，可得，人送还或自然出现。",
            "出行": "顺利愉快，利于访友、聚会、社交活动。",
        },
        "建议": "稳中求进，把握小成机遇，积累成功经验，不急不躁徐图发展。",
    },
    "空亡": {
        "属性": "音信稀时",
        "吉凶": "大凶（虚无之象）",
        "歌诀": "音信稀，求财无利益，失物寻不见，官事有刑伤。病人主凶险，行人有灾殃。畜生多损失，田宅守空房。",
        "解读": {
            "综合": "竹篮打水，徒劳无功，事多落空，付出与收获不成正比。",
            "事业": "计划落空，贵人难遇，所求之事难以达成，另寻出路。",
            "感情": "有缘无分，单相思苦，关系难有实质进展，不宜强求。",
            "财运": "求财不得，反有损失，不宜投资，财务上严防破耗。",
            "健康": "虚症难医，宜安神静养，排查身体隐患，不可大意。",
            "失物": "彻底丢失，不必再寻，或已不可挽回。",
            "出行": "徒劳无功，所往无益，慎重考虑出行计划。",
        },
        "建议": "暂缓行动，不宜强求，静待时机转换，另辟蹊径，重新规划。",
    },
}

# 十二时辰对照
SHICHEN = {
    "子时（23:00-01:00）": 1,
    "丑时（01:00-03:00）": 2,
    "寅时（03:00-05:00）": 3,
    "卯时（05:00-07:00）": 4,
    "辰时（07:00-09:00）": 5,
    "巳时（09:00-11:00）": 6,
    "午时（11:00-13:00）": 7,
    "未时（13:00-15:00）": 8,
    "申时（15:00-17:00）": 9,
    "酉时（17:00-19:00）": 10,
    "戌时（19:00-21:00）": 11,
    "亥时（21:00-23:00）": 12,
}

# 农历月份映射
MONTH_MAP = {
    "正月": 1, "二月": 2, "三月": 3, "四月": 4,
    "五月": 5, "六月": 6, "七月": 7, "八月": 8,
    "九月": 9, "十月": 10, "十一月": 11, "腊月": 12,
}

# 常用占问类型
QUESTION_TYPES = [
    "综合运势", "事业工作", "感情姻缘", "求财生意",
    "健康疾病", "寻物失物", "出行远行", "考试学业",
    "官非诉讼", "开业乔迁", "其他（自定义）",
]


# ============================================================
# 小六壬核心算法
# ============================================================

def calculate_xlr(month: int, day: int, hour: int) -> dict:
    """
    小六壬核心算法：
    从大安宫起，顺时针数月数 -> 日起点
    从日起点起，顺时针数日数 -> 时起点
    从时起点起，顺时针数时数 -> 最终落宫
    """
    # Python列表索引从0开始，六宫索引: 0-大安 1-留连 2-速喜 3-赤口 4-小吉 5-空亡
    # Step 1: 月上起日
    day_start = (month - 1) % 6  # 月数-1是因为大安是第1宫起点
    # Step 2: 日上起时
    hour_start = (day_start + day - 1) % 6
    # Step 3: 时上定卦
    result_idx = (hour_start + hour - 1) % 6
    result_palace = PALACES[result_idx]

    return {
        "palace": result_palace,
        "day_start_palace": PALACES[day_start],
        "hour_start_palace": PALACES[hour_start],
        "month": month,
        "day": day,
        "hour": hour,
    }


def wrap_index(idx: int) -> int:
    """将索引映射到0-5范围（处理负数和大于5的情况）"""
    return idx % 6


# ============================================================
# 农历转换工具（简化版：直接输入数字）
# ============================================================

def get_shichen_name(num: int) -> str:
    """根据时辰数字返回时辰名称"""
    names = ["子时", "丑时", "寅时", "卯时", "辰时", "巳时",
             "午时", "未时", "申时", "酉时", "戌时", "亥时"]
    if 1 <= num <= 12:
        return names[num - 1]
    return f"未知（{num}）"


# ============================================================
# GUI 应用
# ============================================================

class XLRApp:
    def __init__(self, root):
        self.root = root
        self.root.title("小六壬占卜工具")
        self.root.geometry("700x820")
        self.root.configure(bg="#1a1a2e")
        self.root.resizable(False, False)

        self.question_type_var = tk.StringVar(value="综合运势")
        self.custom_question_var = tk.StringVar()
        self.month_var = tk.IntVar(value=1)
        self.day_var = tk.IntVar(value=1)
        self.hour_var = tk.IntVar(value=1)
        self.result_data = None

        self._setup_styles()
        self._build_ui()

    def _setup_styles(self):
        self.BG = "#1a1a2e"
        self.CARD_BG = "#16213e"
        self.ACCENT = "#e94560"
        self.TEXT = "#eaeaea"
        self.SUBTEXT = "#a0a0a0"
        self.FIELD_BG = "#0f3460"

    def _build_ui(self):
        # 标题区
        title_frame = tk.Frame(self.root, bg=self.BG)
        title_frame.pack(fill="x", pady=(20, 10))

        tk.Label(
            title_frame, text="六 壬 卦",
            font=("Microsoft YaHei", 26, "bold"),
            fg=self.ACCENT, bg=self.BG
        ).pack()

        tk.Label(
            title_frame, text="小六壬占卜 · 诸葛马前课",
            font=("Microsoft YaHei", 10),
            fg=self.SUBTEXT, bg=self.BG
        ).pack(pady=(2, 0))

        # 主容器
        main = tk.Frame(self.root, bg=self.BG)
        main.pack(fill="both", expand=True, padx=20, pady=10)

        # ===== 输入区 =====
        input_card = tk.Frame(main, bg=self.CARD_BG, padx=20, pady=15)
        input_card.pack(fill="x", pady=(0, 15))
        input_card.config(highlightbackground=self.ACCENT, highlightthickness=1)

        tk.Label(input_card, text="输入信息",
                 font=("Microsoft YaHei", 13, "bold"),
                 fg=self.ACCENT, bg=self.CARD_BG).pack(anchor="w", pady=(0, 10))

        # 农历月
        row1 = tk.Frame(input_card, bg=self.CARD_BG)
        row1.pack(fill="x", pady=4)
        tk.Label(row1, text="农历月份：",
                 font=("Microsoft YaHei", 10), fg=self.TEXT, bg=self.CARD_BG, width=12, anchor="e").pack(side="left")
        self.month_combo = tk.ttk.Combobox(row1, textvariable=self.month_var,
                                            values=[f"{k}（{v}月）" for k, v in MONTH_MAP.items()],
                                            state="readonly", width=20, font=("Microsoft YaHei", 10))
        self.month_combo.current(0)
        self.month_combo.pack(side="left", padx=5)

        # 农历日
        row2 = tk.Frame(input_card, bg=self.CARD_BG)
        row2.pack(fill="x", pady=4)
        tk.Label(row2, text="农历日期：",
                 font=("Microsoft YaHei", 10), fg=self.TEXT, bg=self.CARD_BG, width=12, anchor="e").pack(side="left")
        self.day_spin = tk.Spinbox(row2, from_=1, to=30, textvariable=self.day_var,
                                    width=18, font=("Microsoft YaHei", 10),
                                    bg=self.FIELD_BG, fg=self.TEXT, buttonbackground=self.CARD_BG)
        self.day_spin.pack(side="left", padx=5)
        tk.Label(row2, text="（初一至三十）",
                 font=("Microsoft YaHei", 9), fg=self.SUBTEXT, bg=self.CARD_BG).pack(side="left")

        # 时辰
        row3 = tk.Frame(input_card, bg=self.CARD_BG)
        row3.pack(fill="x", pady=4)
        tk.Label(row3, text="占卜时辰：",
                 font=("Microsoft YaHei", 10), fg=self.TEXT, bg=self.CARD_BG, width=12, anchor="e").pack(side="left")
        self.hour_combo = tk.ttk.Combobox(row3, textvariable=self.hour_var,
                                           values=list(SHICHEN.keys()),
                                           state="readonly", width=28, font=("Microsoft YaHei", 10))
        self.hour_combo.current(0)
        self.hour_combo.pack(side="left", padx=5)

        # 占问事项
        row4 = tk.Frame(input_card, bg=self.CARD_BG)
        row4.pack(fill="x", pady=(8, 4))
        tk.Label(row4, text="占问事项：",
                 font=("Microsoft YaHei", 10), fg=self.TEXT, bg=self.CARD_BG, width=12, anchor="e").pack(side="left")
        self.qtype_combo = tk.ttk.Combobox(row4, textvariable=self.question_type_var,
                                            values=QUESTION_TYPES,
                                            state="readonly", width=20, font=("Microsoft YaHei", 10))
        self.qtype_combo.pack(side="left", padx=5)

        # 自定义问题输入
        row5 = tk.Frame(input_card, bg=self.CARD_BG)
        row5.pack(fill="x", pady=(4, 0))
        tk.Label(row5, text="自定义问题：",
                 font=("Microsoft YaHei", 10), fg=self.TEXT, bg=self.CARD_BG, width=12, anchor="e").pack(side="left")
        tk.Entry(row5, textvariable=self.custom_question_var,
                 font=("Microsoft YaHei", 10), bg=self.FIELD_BG, fg=self.TEXT,
                 insertbackground=self.TEXT, width=30).pack(side="left", padx=5)

        # 占卦按钮
        tk.Button(main, text="起 卦",
                 font=("Microsoft YaHei", 13, "bold"),
                 bg=self.ACCENT, fg="white", activebackground="#c73e54",
                 command=self.do_divination, cursor="hand2",
                 width=20, height=1).pack(pady=(0, 15))

        # ===== 结果区 =====
        self.result_card = tk.Frame(main, bg=self.CARD_BG, padx=20, pady=15)
        self.result_card.pack(fill="both", expand=True)
        self.result_card.config(highlightbackground="#333", highlightthickness=1)

        self.result_title = tk.Label(self.result_card, text="卦象结果",
                                     font=("Microsoft YaHei", 13, "bold"),
                                     fg=self.ACCENT, bg=self.CARD_BG)
        self.result_title.pack(anchor="w", pady=(0, 5))

        self.result_content = tk.Frame(self.result_card, bg=self.CARD_BG)
        self.result_content.pack(fill="both", expand=True)

        self.placeholder_label = tk.Label(
            self.result_content,
            text="输入农历日期与时辰，点击上方【起卦】按钮获取卦象解读",
            font=("Microsoft YaHei", 10),
            fg=self.SUBTEXT, bg=self.CARD_BG
        )
        self.placeholder_label.pack(pady=40)

    def do_divination(self):
        month = self.month_var.get()
        day = self.day_var.get()
        hour = self.hour_var.get()

        if not (1 <= day <= 30):
            self._show_error("日期请输入 1-30 之间的数字")
            return

        qtype = self.question_type_var.get()
        if qtype == "其他（自定义）":
            qtype = self.custom_question_var.get().strip() or "一般占问"
        question = qtype

        result = calculate_xlr(month, day, hour)
        self.result_data = result

        # 清空旧结果
        for widget in self.result_content.winfo_children():
            widget.destroy()

        palace = result["palace"]
        detail = PALACE_DETAILS[palace]
        star = STARS[palace]
        color = COLORS[palace]
        wuxing = WUXING[palace]
        direction = DIRS[palace]

        # 卦象名称（大字）
        palace_label = tk.Label(
            self.result_content, text=f"【{palace}】",
            font=("Microsoft YaHei", 42, "bold"),
            fg=color, bg=self.CARD_BG
        )
        palace_label.pack(pady=(5, 0))

        # 基本信息行
        info_frame = tk.Frame(self.result_content, bg=self.CARD_BG)
        info_frame.pack(pady=5)
        tk.Label(info_frame, text=f"五行：{wuxing}　方位：{direction}　吉凶：{star}",
                 font=("Microsoft YaHei", 10),
                 fg=self.SUBTEXT, bg=self.CARD_BG).pack()

        # 属性
        tk.Label(self.result_content, text=f"卦象：{detail['属性']}",
                 font=("Microsoft YaHei", 10),
                 fg=self.SUBTEXT, bg=self.CARD_BG).pack()

        # 吉凶标签
        jx_color = "#4CAF50" if "吉" in detail["吉凶"] and "凶" not in detail["吉凶"] else \
                   "#FF9800" if "半" in detail["吉凶"] else "#F44336"
        jx_frame = tk.Frame(self.result_content, bg=self.CARD_BG)
        jx_frame.pack(pady=8)
        tk.Label(jx_frame, text=f"  {detail['吉凶']}  ",
                 font=("Microsoft YaHei", 13, "bold"),
                 fg="white", bg=jx_color, padx=10, pady=2).pack()

        # 歌诀
        gj_frame = tk.Frame(self.result_content, bg=self.CARD_BG, padx=15, pady=8)
        gj_frame.pack(fill="x", pady=(5, 10))
        gj_frame.config(highlightbackground=color, highlightthickness=1)
        tk.Label(gj_frame, text="歌诀",
                 font=("Microsoft YaHei", 9, "bold"),
                 fg=color, bg=self.CARD_BG).pack(anchor="w")
        tk.Label(gj_frame, text=f"「{detail['歌诀']}」",
                 font=("Microsoft YaHei", 10),
                 fg=self.TEXT, bg=self.CARD_BG, wraplength=580, justify="left").pack(anchor="w", pady=(3, 0))

        # 占问类型对应解读
        jd_frame = tk.Frame(self.result_content, bg=self.CARD_BG)
        jd_frame.pack(fill="both", expand=True, pady=(0, 5))

        tk.Label(jd_frame, text="详细解读",
                 font=("Microsoft YaHei", 10, "bold"),
                 fg=self.ACCENT, bg=self.CARD_BG).pack(anchor="w", pady=(0, 5))

        canvas = tk.Canvas(jd_frame, bg=self.CARD_BG, highlightthickness=0,
                           height=200)
        scrollbar = tk.Scrollbar(jd_frame, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=self.CARD_BG)

        scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # 动态解读
        target_key = question if question in detail["解读"] else "综合"
        if target_key not in detail["解读"]:
            target_key = "综合"

        tk.Label(scroll_frame, text=f"【{question}】",
                 font=("Microsoft YaHei", 11, "bold"),
                 fg=color, bg=self.CARD_BG, anchor="w").pack(fill="x", pady=(0, 5))

        content_text = detail["解读"].get(target_key, detail["解读"]["综合"])
        tk.Label(scroll_frame, text=content_text,
                 font=("Microsoft YaHei", 10),
                 fg=self.TEXT, bg=self.CARD_BG, anchor="w", justify="left",
                 wraplength=600).pack(fill="x", pady=(0, 8))

        # 综合解读
        tk.Label(scroll_frame, text="【综合提示】",
                 font=("Microsoft YaHei", 10, "bold"),
                 fg=self.ACCENT, bg=self.CARD_BG, anchor="w").pack(fill="x", pady=(5, 5))
        tk.Label(scroll_frame, text=detail["建议"],
                 font=("Microsoft YaHei", 10),
                 fg="#FFD700", bg=self.CARD_BG, anchor="w",
                 wraplength=600).pack(fill="x", pady=(0, 5))

        # 其他维度参考
        tk.Label(scroll_frame, text="【其他维度参考】",
                 font=("Microsoft YaHei", 9, "bold"),
                 fg=self.SUBTEXT, bg=self.CARD_BG, anchor="w").pack(fill="x", pady=(8, 3))
        other_keys = [k for k in detail["解读"] if k != target_key]
        for k in other_keys[:5]:
            tk.Label(scroll_frame, text=f"　· {k}：{detail['解读'][k]}",
                     font=("Microsoft YaHei", 9),
                     fg=self.SUBTEXT, bg=self.CARD_BG, anchor="w",
                     wraplength=600).pack(fill="x")

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # 推算过程（底部小字）
        proc_frame = tk.Frame(self.result_card, bg=self.CARD_BG)
        proc_frame.pack(fill="x", pady=(5, 0))
        month_name = [k for k, v in MONTH_MAP.items() if v == month][0]
        day_name = f"初{day}" if day <= 10 else (["十一","十二","十三","十四","十五","十六","十七","十八","十九","二十"]+[f"廿{n}" for n in range(1,11)]+[f"三十"])[day-1]
        shichen_name = get_shichen_name(hour)
        proc_text = (
            f"起卦：农历{month_name}{day_name} {shichen_name}　"
            f"月起{month} → {result['day_start_palace']} → "
            f"日起{day} → {result['hour_start_palace']} → "
            f"时起{hour} → 【{palace}】"
        )
        tk.Label(proc_frame, text=proc_text,
                 font=("Microsoft YaHei", 8),
                 fg="#555", bg=self.CARD_BG, anchor="w").pack(fill="x")

    def _show_error(self, msg):
        for widget in self.result_content.winfo_children():
            widget.destroy()
        tk.Label(self.result_content, text=f"错误：{msg}",
                 font=("Microsoft YaHei", 10),
                 fg="red", bg=self.CARD_BG).pack(pady=30)


# ============================================================
# 启动入口
# ============================================================

if __name__ == "__main__":
    import tkinter.ttk as ttk

    root = tk.Tk()
    app = XLRApp(root)
    root.mainloop()
