#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
紫微斗数排盘引擎 - 核心算法(增强版)
Ziwei Doushu (Purple Star Astrology) Chart Calculator

功能:
1. 根据出生年月日时(农历)排出完整命盘
2. 包含十四主星、辅星、煞星的安放
3. 四化飞化计算
4. 十二宫位排列
5. [增强]大限深度分析(十年运详细解读)
6. [增强]流年排盘功能(年度运势)
7. [增强]四化飞星路径分析(影响链追踪)
8. [增强]宫位互照系统(对宫、三合方、追星)
9. [增强]双盘合盘/比较功能(缘分匹配度)

用法:
    python ziwei.py --year 2000 --month 5 --day 15 --hour 13 --gender male
    python ziwei.py --year 1996 --month 2 --day 19 --hour 6 --gender male --dalian
    python ziwei.py --year 1996 --month 2 --day 19 --hour 6 --gender male --liunian 2027
    python ziwei.py --year 1996 --month 2 --day 19 --hour 6 --gender male --feixing
    python ziwei.py --year 1996 --month 2 --day 19 --hour 6 --gender male --huzhao
"""

import argparse
import json
import sys
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

# ============================================================
# 常量定义
# ============================================================

EARTHLY_BRANCHES = ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥']
HEAVENLY_STEMS = ['甲', '乙', '丙', '丁', '戊', '己', '庚', '辛', '壬', '癸']
STEM_WUXING = {
    '甲': '木(阳)', '乙': '木(阴)', '丙': '火(阳)', '丁': '火(阴)',
    '戊': '土(阳)', '己': '土(阴)', '庚': '金(阳)', '辛': '金(阴)',
    '壬': '水(阳)', '癸': '水(阴)'
}
BRANCH_WUXING = {
    '子': '水', '丑': '土', '寅': '木', '卯': '木', '辰': '土', '巳': '火',
    '午': '火', '未': '土', '申': '金', '酉': '金', '戌': '土', '亥': '水'
}
PALACE_NAMES = ['命宫','兄弟','夫妻','子女','财帛','疾厄','迁移','仆役','官禄','田宅','福德','父母']
PALACE_BRANCH_BASE = ['寅','卯','辰','巳','午','未','申','酉','戌','亥','子','丑']

HOUR_STEMS = {
    23:0, 0:0, 1:0, 2:1, 3:1, 4:2, 5:2, 6:3, 7:3,
    8:4, 9:4, 10:5, 11:5, 12:6, 13:6, 14:7, 15:7,
    16:8, 17:8, 18:9, 19:9, 20:10, 21:10, 22:11
}
HOUR_NAMES = ['子','丑','寅','卯','辰','巳','午','未','申','酉','戌','亥']

# 十四主星数据库
MAJOR_STARS = {
    'ziwei': {'name':'紫微','pinyin':'Ziwei','element':'土','polarity':'阳',
        'palace_system':'紫微','category':'帝星',
        'personality':'帝王之星,主宰气运,代表尊贵领导力自尊心强',
        'strengths':'有领导才能气质高贵意志坚定受人尊敬',
        'weaknesses':'自负孤傲过于追求完美缺乏弹性',
        'career':'适合领导岗位管理政治高级专业工作',
        'wealth':'财运中上善理财但不宜投机'},
    'tianji': {'name':'天机','pinyin':'Tianji','element':'木','polarity':'阴',
        'palace_system':'紫微','category':'智星',
        'personality':'智慧之星主思考策划变化多端',
        'strengths':'聪明机智善于分析适应力强创意丰富',
        'weaknesses':'想太多优柔寡断情绪波动容易焦虑',
        'career':'适合策划咨询研究教育IT行业',
        'wealth':'财运平稳需靠智力生财'},
    'taiyang': {'name':'太阳','pinyin':'Taiyang','element':'火','polarity':'阳',
        'palace_system':'紫微','category':'功名星',
        'personality':'光明之星热情积极乐于助人重视名声',
        'strengths':'热情大方积极主动人缘好有正义感',
        'weaknesses':'急躁爱面子有时不够细腻耗散精力',
        'career':'适合公众事业演艺销售外交能源行业',
        'wealth':'财运起伏大白天生者较佳'},
    'wuqu': {'name':'武曲','pinyin':'Wuqu','element':'金','polarity':'阴',
        'palace_system':'紫微','category':'财星',
        'personality':'财帛之星务实稳重精于计算执行力强',
        'strengths':'务实肯干理财能力强执行力高忠诚可靠',
        'weaknesses':'固执不善表达过于计较感情内敛',
        'career':'适合金融会计工程军警实业',
        'wealth':'正财星财运稳健但需辛勤耕耘'},
    'tianfu': {'name':'天府','pinyin':'Tianfu','element':'土','polarity':'阳',
        'palace_system':'天府','category':'储星',
        'personality':'福寿之星宽容厚道重视享受善于储蓄',
        'strengths':'宽厚仁慈生活品味好善于积累人缘佳',
        'weaknesses':'懒散依赖性强缺乏进取心安于现状',
        'career':'适合文职公务不动产服务业餐饮',
        'wealth':'库星善于积攒财富'},
    'tianliang': {'name':'天梁','pinyin':'Tianliang','element':'土','polarity':'阴',
        'palace_system':'紫微','category':'荫星',
        'personality':'荫庇之星正直善良乐于助人有长辈缘',
        'strengths':'正直善良热心助人有责任感受人信赖',
        'weaknesses':'爱说教好为人师有时刻板操心过多',
        'career':'适合医疗法律宗教公益顾问',
        'wealth':'晚年财运佳靠荫庇得财'},
    'tancheng': {'name':'贪狼','pinyin':'Tanlang','element':'木(化气)','polarity':'阳/阴(桃花)',
        'palace_system':'紫微','category':'桃花星',
        'personality':'欲望之星野心勃勃善于社交多才多艺',
        'strengths':'交际能力强多才多艺有魅力善于抓住机会',
        'weaknesses':'欲望过多花心浮躁缺乏专注',
        'career':'适合娱乐餐饮销售公关艺术',
        'wealth':'偏财运强善于投机但风险也大'},
    'jumen': {'name':'巨门','pinyin':'Jumen','element':'水(化气)','polarity':'阴',
        'palace_system':'紫微','category':'暗星',
        'personality':'口舌星能言善辩思虑深是非较多',
        'strengths':'口才好逻辑思维强善于辩论观察敏锐',
        'weaknesses':'多疑易招是非言语伤人内心不安',
        'career':'适合律师教师记者演讲谈判',
        'wealth':'靠口才生财需防口舌破财'},
    'tianxiang': {'name':'天相','pinyin':'Tianxiang','element':'水','polarity':'阴',
        'palace_system':'紫微','category':'辅星',
        'personality':'辅佐之星温和有礼善于协调重视形象',
        'strengths':'温文尔雅协调能力强注重仪表可信赖',
        'weaknesses':'优柔寡断依赖他人缺乏主见怕得罪人',
        'career':'适合行政秘书公关人力资源助理',
        'wealth':'财运平稳宜守成不宜冒险'},
    'tiantong': {'name':'天同','pinyin':'Tiantong','element':'水','polarity':'阳',
        'palace_system':'紫微','category':'福星',
        'personality':'福气之星乐观随和知足常乐人缘极好',
        'strengths':'乐观豁达人缘极佳适应力强有福气',
        'weaknesses':'懒散缺乏斗志逃避困难贪图安逸',
        'career':'适合服务行业休闲产业艺术自由职业',
        'wealth':'福星照命衣食无忧但难大富'},
    'qisha': {'name':'七杀','pinyin':'Qisha','element':'金(化气)','polarity':'阴(阳)',
        'palace_system':'紫微','category':'将星',
        'personality':'肃杀之星魄力十足敢闯敢拼不惧挑战',
        'strengths':'魄力大执行力强敢于突破不服输',
        'weaknesses':'冲动暴躁人际关系紧张起伏不定',
        'career':'适合军警竞技创业外科医生风险行业',
        'wealth':'财运波动大高风险高回报'},
    'pojun': {'name':'破军','pinyin':'Pojun','element':'水(化气)','polarity':'阴',
        'palace_system':'紫微','category':'耗星',
        'personality':'破坏之星喜欢变革不守常规开创性',
        'strengths':'创新能力强勇于改变不拘一格开创性',
        'weaknesses':'破坏性大不稳定反复无常难以持久',
        'career':'适合创新科技设计改革拆迁重建先锋行业',
        'wealth':'大起大落能赚也能花'},
    'lianzhen': {'name':'廉贞','pinyin':'Lianzhen','element':'火(化气)','polarity':'阴',
        'palace_system':'紫微','category':'桃花星',
        'personality':'复杂之星刚柔并济情感丰富善恶分明',
        'strengths':'聪明灵活多才多艺感情热烈有表现欲',
        'weaknesses':'情绪化易惹桃花劫是非多性格矛盾',
        'career':'适合娱乐传播IT军事技术',
        'wealth':'偏财可期但需防因色破财'},
}

MINOR_STARS = {
    'zuofu':{'name':'左辅','type':'吉辅','meaning':'辅助之力增加稳定性和贵人运'},
    'youbi':{'name':'右弼','type':'吉辅','meaning':'暗中助力化解困难'},
    'wenchang':{'name':'文昌','type':'吉文','meaning':'文昌利学业文书考试'},
    'wenqu':{'name':'文曲','type':'吉文','meaning':'文曲利才艺口才艺术'},
    'lucun':{'name':'禄存','type':'吉财','meaning':'禄存守财财运稳健'},
    'tianma':{'name':'天马','type':'吉动','meaning':'天马主动利于变动和外出'},
}

EVIL_STARS = {
    'huogang':{'name':'火铃','type':'煞','meaning':'火铃夹命为忌性急冲动'},
    'lingxing':{'name':'铃星','type':'煞','meaning':'铃星主波折急躁'},
    'diduo':{'name':'地空','type':'煞','meaning':'地空主损耗不切实际'},
    'dijie':{'name':'地劫','type':'煞','meaning':'地劫主劫夺破财'},
}

# ============================================================
# 名人命盘数据库（阳历日期 + 时辰）
# ============================================================
CELEBRITY_DATABASE = {
    '商业': {
        '马云': {'solar': (1964, 9, 10), 'hour': 12, 'gender': 'male',
                 'desc': '阿里巴巴创始人，互联网商业帝国缔造者',
                 'highlight': '命盘显示极强的破格重建之力，官禄宫星曜与互联网商业帝国高度对应'},
        '李嘉诚': {'solar': (1928, 7, 29), 'hour': 4, 'gender': 'male',
                   'desc': '长江实业创始人，亚洲首富',
                   'highlight': '财帛宫四化是研究东方首富命盘的绝佳案例，禄存守财，越积越厚'},
        '任正非': {'solar': (1944, 10, 25), 'hour': 4, 'gender': 'male',
                   'desc': '华为创始人，中国科技教父',
                   'highlight': '七杀入命格局，一生逆风而行，越打压越强大，倪师七杀理论的活教材'},
    },
    '文艺': {
        '张爱玲': {'solar': (1920, 9, 30), 'hour': 2, 'gender': 'female',
                   'desc': '传奇作家，以冷笔写世情',
                   'highlight': '命盘孤独星曜组合与其传奇感情经历、文学成就形成神奇对照'},
        '周杰伦': {'solar': (1979, 1, 18), 'hour': 2, 'gender': 'male',
                   'desc': '华语音乐天王，跨风格创作人',
                   'highlight': '文曲星与贪狼的组合，天生才艺之命，命盘解释了他为何能横跨音乐各风格'},
        '王菲': {'solar': (1969, 8, 8), 'hour': 6, 'gender': 'female',
                 'desc': '华语天后，特立独行的音乐传奇',
                 'highlight': '夫妻宫星曜与其两段传奇婚姻高度对应，感情格局极具研究价值'},
        '林志玲': {'solar': (1974, 11, 29), 'hour': 12, 'gender': 'female',
                   'desc': '亚洲名模，温柔优雅的代表',
                   'highlight': '太阴守命的女性美貌典范，命盘完美印证倪师"太阴入命女孩最漂亮"的论断'},
    },
    '科技': {
        '乔布斯': {'solar': (1955, 2, 24), 'hour': 12, 'gender': 'male',
                   'desc': 'Apple联合创始人，改变世界的创新者',
                   'highlight': '破军入命格局，被亲生父母遗弃又创建苹果帝国，破而后立的命盘典范'},
        '马斯克': {'solar': (1971, 6, 28), 'hour': 6, 'gender': 'male',
                   'desc': 'Tesla/SpaceX创始人，现实版钢铁侠',
                   'highlight': '杀破狼格局的极致体现，命盘中驿马星旺盛，一生在改变人类未来边界'},
    },
    '体育': {
        '姚明': {'solar': (1980, 9, 12), 'hour': 12, 'gender': 'male',
                 'desc': '中国篮球传奇，NBA名人堂成员',
                 'highlight': '天梁守命，高大威严，官禄宫星象与其职业成就高度吻合'},
        '李娜': {'solar': (1982, 2, 26), 'hour': 4, 'gender': 'female',
                 'desc': '中国网球传奇，法网/澳网大满贯得主',
                 'highlight': '七杀化气，命中注定与人竞争，大限流年与法网夺冠时间点精准对应'},
    },
}

# ============================================================
# 农历转换工具
# ============================================================

class LunarCalendar:
    LUNAR_INFO = [
        0x04bd8, 0x04ae0, 0x0a570, 0x054d5, 0x0d260, 0x0d950, 0x16554, 0x056a0, 0x09ad0, 0x055d2,
        0x04ae0, 0x0a5b6, 0x0a4d0, 0x0d250, 0x1d255, 0x0b540, 0x0d6a0, 0x0ada2, 0x095b0, 0x14977,
        0x04970, 0x0a4b0, 0x0b4b5, 0x06a50, 0x06d40, 0x1ab54, 0x02b60, 0x09570, 0x052f2, 0x04970,
        0x06566, 0x0d4a0, 0x0ea50, 0x06e95, 0x05ad0, 0x02b60, 0x186e3, 0x092e0, 0x1c8d7, 0x0c950,
        0x0d4a0, 0x1d8a6, 0x0b550, 0x056a0, 0x1a5b4, 0x025d0, 0x092d0, 0x0d2b2, 0x0a950, 0x0b557,
        0x06ca0, 0x0b550, 0x15355, 0x04da0, 0x0a5d0, 0x14573, 0x052d0, 0x0a9a8, 0x0e950, 0x06aa0,
        0x0aea6, 0x0ab50, 0x04b60, 0x0aae4, 0x0a570, 0x05260, 0x0f263, 0x0d950, 0x05b57, 0x056a0,
        0x096d0, 0x04dd5, 0x04ad0, 0x0a4d0, 0x0d4d4, 0x0d250, 0x0d558, 0x0b540, 0x0b5a0, 0x195a6,
        0x095b0, 0x049b0, 0xa974, 0x0a4b0, 0xb27a, 0x06a50, 0x06d40, 0x0af46, 0x0ab60, 0x09570,
        0x04af5, 0x04970, 0x64b0, 0x074a3, 0x0ea50, 0x06b58, 0x055c0, 0x0ab60, 0x096d5, 0x092e0,
        0x0c960, 0x0d954, 0x0d4a0, 0x0da50, 0x07552, 0x056a0, 0x0abb7, 0x025d0, 0x092d0, 0xcab5,
        0x0a950, 0x0b4a0, 0xbaa4, 0xad50, 0x055d9, 0x04ba0, 0x0a5b0, 0x15176, 0x052b0, 0x0a930,
        0x07954, 0x06aa0, 0x0ad50, 0x05b52, 0x04b60, 0x0a6e6, 0x0a4e0, 0x0d260, 0x0ea65, 0x0d530,
        0x05aa0, 0x076a3, 0x096d0, 0x04afb, 0x04ad0, 0x0a4d0, 0x1d0b6, 0x0d250, 0x0d520, 0x0dd45,
        0x0b5a0, 0x056d0, 0x055b2, 0x049b0, 0x0a577, 0x0a4b0, 0xaa50, 0x1b255, 0x06d20, 0x0ada0,
    ]
    START_YEAR = 1900
    END_YEAR = 2100

    @classmethod
    def leap_month(cls, year):
        if year < cls.START_YEAR or year > cls.END_YEAR: return 0
        info = cls.LUNAR_INFO[year - cls.START_YEAR]
        return info & 0xf

    @classmethod
    def lunar_days(cls, year, month, is_leap=False):
        if year < cls.START_YEAR or year > cls.END_YEAR: return 30
        info = cls.LUNAR_INFO[year - cls.START_YEAR]
        if is_leap: return 29 if (info >> 16) & 0x1 else 0
        return 29 if info & (0x10000 >> month) else 30

    @classmethod
    def lunar_year_days(cls, year):
        if year < cls.START_YEAR or year > cls.END_YEAR: return 354
        sum_days = 348
        info = cls.LUNAR_INFO[year - cls.START_YEAR]
        for i in range(12):
            if info & (0x10000 >> i): sum_days += 1
        if cls.leap_month(year): sum_days += 29
        return sum_days


# ============================================================
# 天干地支推算
# ============================================================

def get_gan_zhi_year(lunar_year):
    offset = (lunar_year - 4) % 60
    stem = HEAVENLY_STEMS[offset % 10]
    branch = EARTHLY_BRANCHES[offset % 12]
    return f'{stem}{branch}'

def get_gan_zhi_month(lunar_year, lunar_month):
    year_gan_idx = (lunar_year - 4) % 10
    base_stem = [2, 4, 6, 8, 0][year_gan_idx % 5]
    stem_idx = (base_stem + lunar_month - 1) % 10
    branch_idx = (lunar_month + 1) % 12
    return f'{HEAVENLY_STEMS[stem_idx]}{EARTHLY_BRANCHES[branch_idx]}'

def get_gan_zhi_day(solar_date):
    base_date = datetime(1900, 1, 1)
    delta = (solar_date - base_date).days
    offset = delta + 10
    stem = HEAVENLY_STEMS[offset % 10]
    branch = EARTHLY_BRANCHES[offset % 12]
    return f'{stem}{branch}'

def get_gan_zhi_hour(day_gan, hour_idx):
    day_gan_idx = HEAVENLY_STEMS.index(day_gan[0])
    base_stem = [0, 2, 4, 6, 8][day_gan_idx % 5]
    stem_idx = (base_stem + hour_idx) % 10
    return f'{HEAVENLY_STEMS[stem_idx]}{EARTHLY_BRANCHES[hour_idx]}'


# ============================================================
# 五行局数确定
# ============================================================

def get_wuxing_ju(year_gan, month_palace_branch):
    gan_ju_base = {
        '甲': 5, '己': 5, '乙': 3, '庚': 3,
        '丙': 6, '辛': 6, '丁': 4, '壬': 4,
        '戊': 2, '癸': 2,
    }
    return gan_ju_base.get(year_gan, 5)


# ============================================================
# 四化星表
# ============================================================

SIHUA_TABLE = {
    '甲': {'化禄':'廉贞','化权':'破军','化科':'武曲','化忌':'太阳'},
    '乙': {'化禄':'天机','化权':'天梁','化科':'紫微','化忌':'太阴'},
    '丙': {'化禄':'天同','化权':'天机','化科':'文昌','化忌':'廉贞'},
    '丁': {'化禄':'太阴','化权':'天同','化科':'天机','化忌':'巨门'},
    '戊': {'化禄':'贪狼','化权':'太阴','化科':'右弼','化忌':'天机'},
    '己': {'化禄':'武曲','化权':'贪狼','化科':'天梁','化忌':'文曲'},
    '庚': {'化禄':'太阳','化权':'武曲','化科':'太阴','化忌':'天同'},
    '辛': {'化禄':'巨门','化权':'太阳','化科':'文曲','化忌':'文昌'},
    '壬': {'化禄':'天梁','化权':'紫微','化科':'左辅','化忌':'武曲'},
    '癸': {'化禄':'破军','化权':'巨门','化科':'太阴','化忌':'贪狼'},
}

# ============================================================
# 安星法核心算法 - ZiweiChart类
# ============================================================

class ZiweiChart:
    """紫微斗数命盘"""

    def __init__(self, year, month, day, hour, gender='male',
                 leap_month=False, solar_date=None):
        self.lunar_year = year
        self.lunar_month = month
        self.lunar_day = day
        self.hour = hour
        self.gender = gender
        self.leap_month = leap_month
        self.solar_date = solar_date or datetime.now()

        if isinstance(hour, int) and 0 <= hour <= 23:
            self.hour_idx = HOUR_STEMS.get(hour, hour % 12 if hour < 24 else 0)
        else:
            self.hour_idx = hour

        self.palaces: Dict[str, dict] = {}
        self.ming_palace_idx: int = 0
        self.shen_palace_idx: int = 0
        self.wuxing_ju: int = 5

        self._build_chart()

    def _build_chart(self):
        self._locate_ming_palace()
        self._arrange_palaces()
        self._place_major_stars()
        self._place_minor_stars()
        self._place_sihua()
        self._locate_shen_palace()

    def _locate_ming_palace(self):
        self.ming_palace_idx = (self.lunar_month + self.hour_idx - 2) % 12

    def _arrange_palaces(self):
        for i in range(12):
            palace_name = PALACE_NAMES[i]
            branch_idx = (self.ming_palace_idx + i) % 12
            branch = PALACE_BRANCH_BASE[branch_idx]
            self.palaces[palace_name] = {
                'index': i, 'branch': branch,
                'major_stars': [], 'minor_stars': [],
                'evil_stars': [], 'sihua': {}, 'stem': '',
                'palace_name': palace_name,
            }
        self._set_palace_stems()

    def _set_palace_stems(self):
        ygz = get_gan_zhi_year(self.lunar_year)
        mgz = get_gan_zhi_month(self.lunar_year, self.lunar_month)
        ming_gan_idx = HEAVENLY_STEMS.index(mgz[0])
        for i in range(12):
            palace_key = PALACE_NAMES[i]
            gan_idx = (ming_gan_idx + i) % 10
            self.palaces[palace_key]['stem'] = HEAVENLY_STEMS[gan_idx]

    def _place_major_stars(self):
        year_ganzhi = get_gan_zhi_year(self.lunar_year)
        year_gan = year_ganzhi[0]
        year_branch = year_ganzhi[1]
        ming_branch = self.palaces['命宫']['branch']
        self.wuxing_ju = get_wuxing_ju(year_gan, ming_branch)

        ziwei_pos = self._locate_ziwei(year_gan, year_branch, self.lunar_month, self.lunar_day)
        self._place_ziwei_system(ziwei_pos)

        tianfu_pos = (ziwei_pos + 6) % 12
        self._place_tianfu_system(tianfu_pos)

    def _locate_ziwei(self, year_gan, year_branch, month, day):
        ziwei_base = {
            '甲':0,'乙':1,'丙':2,'丁':3,'戊':4,'己':5,'庚':6,'辛':7,'壬':8,'癸':9,
        }
        base_offset = ziwei_base.get(year_gan, 0)
        day_adjust = (day - 1) % 12
        return (base_offset + day_adjust) % 12

    def _place_ziwei_system(self, ziwei_pos):
        self._add_star_to_palace_by_pos('ziwei', ziwei_pos)
        tianji_pos = (ziwei_pos + 1) % 12
        self._add_star_to_palace_by_pos('tianji', tianji_pos)
        taiyang_pos = (tianji_pos + 1) % 12
        self._add_star_to_palace_by_pos('taiyang', taiyang_pos)
        wuqu_pos = (taiyang_pos + 1) % 12
        self._add_star_to_palace_by_pos('wuqu', wuqu_pos)
        tiantong_pos = (wuqu_pos + 1) % 12
        self._add_star_to_palace_by_pos('tiantong', tiantong_pos)
        lianzhen_pos = (tiantong_pos + 1) % 12
        self._add_star_to_palace_by_pos('lianzhen', lianzhen_pos)
        self._add_star_to_palace_by_pos('tanlang', ziwei_pos)
        self._add_star_to_palace_by_pos('jumen', tianji_pos)
        self._add_star_to_palace_by_pos('tianxiang', wuqu_pos)
        tianliang_pos = (tiantong_pos + 1) % 12
        self._add_star_to_palace_by_pos('tianliang', tianliang_pos)
        qisha_pos = (lianzhen_pos + 2) % 12
        self._add_star_to_palace_by_pos('qisha', qisha_pos)
        pojun_pos = (lianzhen_pos + 1) % 12
        self._add_star_to_palace_by_pos('pojun', pojun_pos)

    def _place_tianfu_system(self, tianfu_pos):
        self._add_star_to_palace_by_pos('tianfu', tianfu_pos)
        taiyin_pos = (tianfu_pos - 1) % 12
        self._add_star_to_palace_by_pos('taiyin' if 'taiyin' in MAJOR_STARS else None, taiyin_pos)

    def _add_star_to_palace_by_pos(self, star_key, pos):
        if star_key is None or star_key not in MAJOR_STARS:
            return
        ming_branch_idx = PALACE_BRANCH_BASE.index(self.palaces['命宫']['branch'])
        target_branch_idx = pos % 12
        offset = (target_branch_idx - ming_branch_idx) % 12
        target_palace_idx = offset
        if target_palace_idx < 12:
            palace_name = PALACE_NAMES[target_palace_idx]
            self.palaces[palace_name]['major_stars'].append(star_key)

    def _place_minor_stars(self):
        zuofu_pos = (self.hour_idx + 1) % 12
        youbi_pos = (self.hour_idx - 1) % 12
        day_gz = get_gan_zhi_day(self.solar_date)
        day_gan = day_gz[0]
        gan_idx = HEAVENLY_STEMS.index(day_gan)
        wenchang_pos = (gan_idx * 2) % 12
        wenqu_pos = (gan_idx * 2 + 6) % 12
        lu_cun_pos = (self.ming_palace_idx + 3) % 12
        year_gz = get_gan_zhi_year(self.lunar_year)
        year_branch_idx = EARTHLY_BRANCHES.index(year_gz[1])
        tianma_pos = (year_branch_idx + 2) % 12

        minor_positions = {
            'zuofu': zuofu_pos, 'youbi': youbi_pos,
            'wenchang': wenchang_pos, 'wenqu': wenqu_pos,
            'lucun': lu_cun_pos, 'tianma': tianma_pos,
        }
        for star_key, pos in minor_positions.items():
            if star_key in MINOR_STARS:
                ming_branch = self.palaces['命宫']['branch']
                ming_bidx = PALACE_BRANCH_BASE.index(ming_branch)
                target_bidx = (ming_bidx + pos) % 12
                for pname, pdata in self.palaces.items():
                    if pdata['branch'] == PALACE_BRANCH_BASE[target_bidx]:
                        pdata['minor_stars'].append(star_key)
                        break

        diduo_pos = (self.ming_palace_idx + 6) % 12
        dijie_pos = (self.ming_palace_idx + 9) % 12
        evil_positions = {
            'diduo': diduo_pos, 'dijie': dijie_pos,
            'huogang': (self.hour_idx + 4) % 12,
            'lingxing': (self.hour_idx + 5) % 12,
        }
        for star_key, pos in evil_positions.items():
            if star_key in EVIL_STARS:
                ming_branch = self.palaces['命宫']['branch']
                ming_bidx = PALACE_BRANCH_BASE.index(ming_branch)
                target_bidx = (ming_bidx + pos) % 12
                for pname, pdata in self.palaces.items():
                    if pdata['branch'] == PALACE_BRANCH_BASE[target_bidx]:
                        pdata['evil_stars'].append(star_key)
                        break

    def _place_sihua(self):
        year_gz = get_gan_zhi_year(self.lunar_year)
        year_gan = year_gz[0]
        if year_gan not in SIHUA_TABLE: return
        sihua = SIHUA_TABLE[year_gan]
        star_name_to_key = {}
        for key, data in MAJOR_STARS.items():
            star_name_to_key[data['name']] = key
        for hua_type, star_name in sihua.items():
            star_key = star_name_to_key.get(star_name)
            if not star_key: continue
            for pname, pdata in self.palaces.items():
                if star_key in pdata['major_stars']:
                    pdata['sihua'][hua_type] = star_name
                    break

    def _locate_shen_palace(self):
        self.shen_palace_idx = (self.lunar_month - 1 - self.hour_idx) % 12

    # ---- 基本输出方法 ----

    def detect_patterns(self):
        """检测命盘中的格局（吉格/中格/助力格/恶格/基础格局）"""
        patterns = []
        palaces = self.palaces
        ming_palace = palaces['命宫']
        ming_branch_idx = PALACE_BRANCH_BASE.index(ming_palace['branch'])

        # ---- 辅助函数 ----
        def get_star_names(palace):
            return [MAJOR_STARS[s]['name'] for s in palace.get('major_stars', []) if s in MAJOR_STARS]

        def has_star(palace, star_name):
            return star_name in get_star_names(palace)

        def find_star_palace(star_name):
            for p in palaces.values():
                if has_star(p, star_name): return p
            return None

        def get_sanfang_palaces():
            branches = [ming_branch_idx, (ming_branch_idx + 4) % 12, (ming_branch_idx + 8) % 12, (ming_branch_idx + 6) % 12]
            return [p for p in palaces.values() if PALACE_BRANCH_BASE.index(p['branch']) in branches]

        def get_sanfang_star_set():
            stars = set()
            for p in get_sanfang_palaces():
                stars.update(get_star_names(p))
            return stars

        def get_star_sihua(palace, star_name):
            for ht, sn in palace.get('sihua', {}).items():
                if sn == star_name: return ht
            return None

        # ---- 吉格检测 ----

        # 1. 君臣庆会
        if has_star(ming_palace, '紫微'):
            sf_set = get_sanfang_star_set()
            if '左辅' in sf_set and '右弼' in sf_set:
                patterns.append({
                    'name': '君臣庆会',
                    'level': 'excellent',
                    'description': '紫微入命，左辅右弼同会，帝王得贤臣辅佐，主大富大贵、统御之命。',
                    'palaces': ['命宫'],
                    'conditions': {'required': ['紫微入命', '左辅右弼同会三方四正']},
                    'source': '《紫微斗数全书·君臣庆会格》'
                })

        # 2. 紫府同宫
        ziwei_p = find_star_palace('紫微')
        tianfu_p = find_star_palace('天府')
        if ziwei_p and tianfu_p and PALACE_BRANCH_BASE.index(ziwei_p['branch']) == PALACE_BRANCH_BASE.index(tianfu_p['branch']):
            patterns.append({
                'name': '紫府同宫',
                'level': 'excellent',
                'description': '紫微天府同宫，帝相并临，尊贵之命。主品行端正、衣食无忧、有领导才能。',
                'palaces': [ziwei_p['branch']],
                'conditions': {'required': ['紫微天府同宫']},
                'source': '《紫微斗数全书·紫府同宫格》'
            })

        # 3. 杀破狼
        sf_set = get_sanfang_star_set()
        if '七杀' in sf_set and '破军' in sf_set and '贪狼' in sf_set:
            patterns.append({
                'name': '杀破狼',
                'level': 'good',
                'description': '七杀、破军、贪狼三星会命，开创闯荡之命格。一生变动多、不甘平凡。',
                'palaces': [p['branch'] for p in get_sanfang_palaces() if any(s in get_star_names(p) for s in ['七杀', '破军', '贪狼'])],
                'conditions': {'required': ['七杀、破军、贪狼三星齐入命宫三方四正']},
                'source': '《紫微斗数全书·杀破狼》'
            })

        # 4. 机月同梁
        if all(s in sf_set for s in ['天机', '太阴', '天同', '天梁']):
            patterns.append({
                'name': '机月同梁',
                'level': 'excellent',
                'description': '天机太阴天同天梁四星齐入命迁财官，文质彬彬、聪慧善谋。适合公职、学术、文艺、医疗。',
                'palaces': [p['branch'] for p in get_sanfang_palaces()],
                'conditions': {'required': ['天机、太阴、天同、天梁四星齐入命宫三方四正']},
                'source': '《紫微斗数全书·机月同梁格》'
            })

        # ---- 助力格检测 ----

        # 1. 辅弼同会
        if '左辅' in sf_set and '右弼' in sf_set:
            patterns.append({
                'name': '辅弼同会',
                'level': 'good',
                'description': '左辅右弼同会命宫三方四正，主一生贵人不绝、人缘极佳。',
                'palaces': ['命宫'],
                'conditions': {'required': ['左辅、右弼同会命宫三方四正']},
                'source': '《紫微斗数全书·辅弼论》'
            })

        # 2. 昌曲同会
        if '文昌' in sf_set and '文曲' in sf_set:
            patterns.append({
                'name': '昌曲同会',
                'level': 'good',
                'description': '文昌文曲同会三方四正，主才华横溢、口才文笔俱佳。',
                'palaces': ['命宫'],
                'conditions': {'required': ['文昌、文曲同会命宫三方四正']},
                'source': '《紫微斗数全书·文星论》'
            })

        # 3. 双禄朝垣
        sf_palaces = get_sanfang_palaces()
        has_lu = any('化禄' in p.get('sihua', {}).values() for p in sf_palaces)
        has_lucun = any(has_star(p, '禄存') for p in sf_palaces)
        if has_lu and has_lucun:
            patterns.append({
                'name': '双禄朝垣',
                'level': 'excellent',
                'description': '化禄、禄存同会命宫三方四正，财源涌动、衣食丰足。',
                'palaces': [p['branch'] for p in sf_palaces],
                'conditions': {'required': ['化禄会照三方四正', '禄存会照三方四正']},
                'source': '《紫微斗数全书·双禄朝垣》'
            })

        # 4. 三奇加会
        has_all_sihua = all(
            any(sn == name for p in sf_palaces for sn in p.get('sihua', {}).values())
            for name in ['化禄', '化权', '化科']
        )
        if has_all_sihua:
            patterns.append({
                'name': '三奇加会',
                'level': 'excellent',
                'description': '化禄、化权、化科三吉化齐会命宫三方四正，功名、财富、贵人三全。',
                'palaces': [p['branch'] for p in sf_palaces],
                'conditions': {'required': ['化禄、化权、化科三吉化齐会命宫三方四正']},
                'source': '《紫微斗数全书·三奇加会》'
            })

        # 5. 禄存守命/身
        lucun_p = find_star_palace('禄存')
        if lucun_p:
            in_ming = PALACE_BRANCH_BASE.index(lucun_p['branch']) == ming_branch_idx
            patterns.append({
                'name': '禄存守命' if in_ming else '禄存守身',
                'level': 'good',
                'description': '禄存坐命，主一生衣食无忧、财禄稳定。性格保守，善积累。' if in_ming else '禄存入身宫，主中年后财源稳定、得禄自享。',
                'palaces': ['命宫' if in_ming else '身宫'],
                'conditions': {'required': ['禄存入命宫'] if in_ming else ['禄存入身宫']},
                'source': '《紫微斗数全书·禄存星》'
            })

        # ---- 恶格检测 ----

        # 1. 化忌入命/迁
        for pname, p in palaces.items():
            if pname in ['命宫', '迁移宫']:
                for ht, sn in p.get('sihua', {}).items():
                    if ht == '化忌':
                        in_ming = pname == '命宫'
                        patterns.append({
                            'name': f'{sn}化忌入命',
                            'level': 'caution',
                            'description': f'{sn}化忌坐命宫，需留意自身固执、心理障碍或健康隐患。' if in_ming else f'{sn}化忌坐迁移宫，外出、远行易有波折。',
                            'palaces': [p['branch']],
                            'conditions': {'required': [f'{sn}化忌坐命宫'] if in_ming else [f'{sn}化忌坐迁移宫']},
                            'source': '《紫微斗数全书》'
                        })

        # 2. 羊陀夹忌
        ming_idx = PALACE_NAMES.index('命宫')
        prev_p = palaces[PALACE_NAMES[(ming_idx - 1) % 12]]
        next_p = palaces[PALACE_NAMES[(ming_idx + 1) % 12]]
        prev_sha = set(EVIL_STARS.get(s, {}).get('name', '') for s in prev_p.get('evil_stars', []))
        next_sha = set(EVIL_STARS.get(s, {}).get('name', '') for s in next_p.get('evil_stars', []))
        has_ji_in_ming = any(ht == '化忌' for ht in ming_palace.get('sihua', {}).keys())
        if has_ji_in_ming and ('擎羊' in prev_sha and '陀罗' in next_sha or '陀罗' in prev_sha and '擎羊' in next_sha):
            patterns.append({
                'name': '羊陀夹忌',
                'level': 'caution',
                'description': '化忌坐命，左右擎羊陀罗夹命，主一生劳碌奔波、坎坷不顺。',
                'palaces': ['命宫', prev_p['branch'], next_p['branch']],
                'conditions': {'required': ['化忌坐命', '擎羊陀罗分居命宫前后两宫']},
                'source': '《紫微斗数骨髓赋·羊陀夹忌》'
            })

        return patterns

    def get_patterns_text(self):
        """输出格局识别结果"""
        patterns = self.detect_patterns()
        lines = []
        lines.append('')
        lines.append('=' * 70)
        lines.append('                    【格局识别结果】')
        lines.append('=' * 70)

        if not patterns:
            lines.append('  本命盘未检测到明显格局，基础配置尚可。')
            lines.append('=' * 70)
            return '\n'.join(lines)

        # 按级别分组
        excellent = [p for p in patterns if p['level'] == 'excellent']
        good = [p for p in patterns if p['level'] == 'good']
        neutral = [p for p in patterns if p['level'] == 'neutral']
        caution = [p for p in patterns if p['level'] == 'caution']

        if excellent:
            lines.append('')
            lines.append('【吉格 excellent】')
            for p in excellent:
                lines.append(f'  ★ {p["name"]}')
                lines.append(f'     {p["description"]}')
                lines.append(f'     涉及宫位: {", ".join(p["palaces"])}')
                lines.append(f'     出处: {p["source"]}')
                lines.append('')

        if good:
            lines.append('【助力格 good】')
            for p in good:
                lines.append(f'  ◆ {p["name"]}')
                lines.append(f'     {p["description"]}')
                lines.append(f'     涉及宫位: {", ".join(p["palaces"])}')
                lines.append('')

        if caution:
            lines.append('【恶格 caution】')
            for p in caution:
                lines.append(f'  ⚠ {p["name"]}')
                lines.append(f'     {p["description"]}')
                lines.append(f'     涉及宫位: {", ".join(p["palaces"])}')
                lines.append('')

        lines.append('=' * 70)
        return '\n'.join(lines)

    def to_text(self):
        lines = []
        lines.append('=' * 70)
        lines.append('                    紫 微 斗 数 命 盘')
        lines.append('=' * 70)
        ygz = get_gan_zhi_year(self.lunar_year)
        mgz = get_gan_zhi_month(self.lunar_year, self.lunar_month)
        dgz = get_gan_zhi_day(self.solar_date)
        hgz = get_gan_zhi_hour(dgz[0], self.hour_idx)
        gender_str = '男' if self.gender == 'male' else '女'
        ju_names = {2:'水二局',3:'木三局',4:'金四局',5:'土五局',6:'火六局'}
        lines.append('')
        lines.append('【基本信息】')
        lines.append(f'  出生时间: 农历 {self.lunar_year}年{self.lunar_month}月{self.lunar_day}日 {HOUR_NAMES[self.hour_idx]}时')
        lines.append(f'  性别: {gender_str}')
        lines.append(f'  年柱: {ygz}  月柱: {mgz}  日柱: {dgz}  时柱: {hgz}')
        lines.append(f'  五行局: {ju_names.get(self.wuxing_ju, "未知")}')
        lines.append(f'  命宫: {self.palaces["命宫"]["branch"]}宫')
        shen_pn = PALACE_NAMES[self.shen_palace_idx]
        lines.append(f'  身宫: {shen_pn}({self.palaces[shen_pn]["branch"]}宫)')
        lines.append('')
        ygz_gan = ygz[0]
        if ygz_gan in SIHUA_TABLE:
            lines.append(f'【{ygz_gan}年四化】')
            for ht, sn in SIHUA_TABLE[ygz_gan].items():
                lines.append(f'  {ht}: {sn}')
            lines.append('')
        lines.append('-' * 70)
        lines.append('【十二宫位详解】')
        lines.append('-' * 70)
        lines.append('')
        for i in range(12):
            pname = PALACE_NAMES[i]; p = self.palaces[pname]
            lines.append(f'--- 第{i+1}宫: {pname}({p["branch"]}) ---')
            lines.append(f'  宫干: {p["stem"]}')
            if p['major_stars']:
                star_names = []
                for sk in p['major_stars']:
                    if sk in MAJOR_STARS:
                        sdata = MAJOR_STARS[sk]
                        sihua_info = ''
                        for htx, snx in p['sihua'].items():
                            if sdata['name'] == snx: sihua_info = f' [{htx}]'
                        star_names.append(f'{sdata["name"]}{sihua_info}')
                    else: star_names.append(sk)
                lines.append(f'  主星: {" ".join(star_names)}')
            else:
                lines.append('  主星: (无主星) -> 借星安宫')
            if p['minor_stars']:
                minor_names = [MINOR_STARS[s]['name'] for s in p['minor_stars'] if s in MINOR_STARS]
                lines.append(f'  辅星: {" ".join(minor_names)}')
            if p['evil_stars']:
                evil_names = [EVIL_STARS[s]['name'] for s in p['evil_stars'] if s in EVIL_STARS]
                lines.append(f'  煞星: {" ".join(evil_names)}')
            if p['sihua']:
                hua_list = [f'{k}:{v}' for k,v in p['sihua'].items()]
                lines.append(f'  四化: {" | ".join(hua_list)}')
            lines.append('')
        lines.append('=' * 70)
        return '\n'.join(lines)

    def to_json(self):
        data = {
            'basic_info': {
                'lunar_year': self.lunar_year,
                'lunar_month': self.lunar_month,
                'lunar_day': self.lunar_day,
                'hour': self.hour,
                'hour_name': HOUR_NAMES[self.hour_idx],
                'gender': self.gender,
                'wuxing_ju': self.wuxing_ju,
                'year_ganzhi': get_gan_zhi_year(self.lunar_year),
                'month_ganzhi': get_gan_zhi_month(self.lunar_year, self.lunar_month),
                'day_ganzhi': get_gan_zhi_day(self.solar_date),
                'hour_ganzhi': get_gan_zhi_hour(get_gan_zhi_day(self.solar_date)[0], self.hour_idx),
                'ming_palace_branch': self.palaces['命宫']['branch'],
                'shen_palace': PALACE_NAMES[self.shen_palace_idx],
            },
            'palaces': {},
            'sihua': SIHUA_TABLE.get(get_gan_zhi_year(self.lunar_year)[0], {}),
        }
        for pname, pdata in self.palaces.items():
            pd = {'branch': pdata['branch'], 'stem': pdata['stem'],
                  'major_stars': [], 'minor_stars': [], 'evil_stars': [], 'sihua': pdata['sihua']}
            for sk in pdata['major_stars']:
                if sk in MAJOR_STARS: pd['major_stars'].append({'key': sk, **MAJOR_STARS[sk]})
            for sk in pdata['minor_stars']:
                if sk in MINOR_STARS: pd['minor_stars'].append({'key': sk, **MINOR_STARS[sk]})
            for sk in pdata['evil_stars']:
                if sk in EVIL_STARS: pd['evil_stars'].append({'key': sk, **EVIL_STARS[sk]})
            data['palaces'][pname] = pd
        return json.dumps(data, ensure_ascii=False, indent=2)

    # ============================================================
    # 【功能1】大限深度分析
    # ============================================================

    def get_dalian_analysis(self, current_age=None):
        if current_age is None:
            from datetime import date as _date
            current_age = _date.today().year - self.lunar_year

        ju = self.wuxing_ju
        ju_start_age = {2:5,3:8,4:10,5:12,6:15}.get(ju,10)

        year_ganzhi = get_gan_zhi_year(self.lunar_year)
        year_gan_idx = HEAVENLY_STEMS.index(year_ganzhi[0])
        is_yang_stem = year_gan_idx % 2 == 0
        is_male = self.gender == 'male'
        forward = (is_yang_stem and is_male) or (not is_yang_stem and not is_male)

        dalian_list = []; ming_idx = self.ming_palace_idx
        for i in range(12):
            palace_idx = (ming_idx + i) % 12 if forward else (ming_idx - i + 12) % 12
            pname = PALACE_NAMES[palace_idx]; pdata = self.palaces[pname]
            start_age = ju_start_age + i * ju; end_age = start_age + ju - 1
            is_current = start_age <= current_age <= end_age
            score = self._calc_palace_fortune_score(pdata)
            major_info = [{'key':sk,'name':MAJOR_STARS[sk]['name'],'element':MAJOR_STARS[sk]['element'],'category':MAJOR_STARS[sk]['category']} for sk in pdata['major_stars'] if sk in MAJOR_STARS]
            minor_names = [MINOR_STARS[s]['name'] for s in pdata['minor_stars'] if s in MINOR_STARS]
            evil_names = [EVIL_STARS[s]['name'] for s in pdata['evil_stars'] if s in EVIL_STARS]
            dalian_list.append({
                'order':i+1,'palace_name':pname,'branch':pdata['branch'],
                'stem':pdata['stem'],'start_age':start_age,'end_age':end_age,
                'is_current':is_current,'fortune_score':score,
                'fortune_level':self._score_to_level(score),
                'major_stars':major_info,'minor_stars':minor_names,
                'evil_stars':evil_names,'sihua':pdata['sihua'],
                'interpretation':self._gen_dalian_interpretation(pname,pdata,start_age,end_age),
            })
        return {'wuxing_ju':ju,'ju_name':{2:'水二局',3:'木三局',4:'金四局',5:'土五局',6:'火六局'}.get(ju),
                'start_age':ju_start_age,'gender_direction':'顺行'if forward else '逆行',
                'current_age':current_age,'dalian':dalian_list}

    def _calc_palace_fortune_score(self, pd):
        score = 50
        for sk in pd.get('major_stars',[]):
            if sk in ['ziwei','tianfu']: score += 15
            elif sk in ['taiyang','tiantong','tianliang']: score += 10
            elif sk in ['wuqu','tianxiang']: score += 8
            else: score += 3
        score += len(pd.get('minor_stars',[])) * 4
        for ht in pd.get('sihua',{}):
            if ht=='化忌': score -= 15
            elif ht=='化禄': score += 12
            elif ht=='化权': score += 8
            elif ht=='化科': score += 6
        score -= len(pd.get('evil_stars',[])) * 7
        if not pd.get('major_stars'): score -= 10
        return max(5, min(100, score))

    def _score_to_level(self, score):
        if score>=80: return '大吉'
        elif score>=65: return '吉'
        elif score>=50: return '平'
        elif score>=35: return '凶'
        else: return '大凶'

    def _gen_dalian_interpretation(self, pname, pd, start, end):
        interp_map = {
            '命宫':f'{start}-{end}岁:人生核心阶段,重大抉择多发。',
            '兄弟':f'{start}-{end}岁:人际合伙关键期,宜谨慎合作签约。',
            '夫妻':f'{start}-{end}岁:感情婚姻重要阶段。',
            '子女':f'{start}-{end}岁:子女/创意/投资运。',
            '财帛':f'{start}-{end}岁:财运起伏较大,需理财规划。',
            '疾厄':f'{start}-{end}岁:健康关注期,注意身体信号。',
            '迁移':f'{start}-{end}岁:变动发展之期,外出跳槽皆可能。',
            '仆役':f'{start}-{end}岁:朋友人脉运,需辨良莠。',
            '官禄':f'{start}-{end}岁:事业高峰或转折期,升迁机会多。',
            '田宅':f'{start}-{end}岁:房产家运相关,置业变动可能。',
            '福德':f'{start}-{end}岁:精神世界重建期,价值观转变。',
            '父母':f'{start}-{end}岁:长辈权威/贵人运,可得也需尽孝。',
        }
        base = interp_map.get(pname, f'{start}-{end}岁:平稳过渡。')
        stars = pd.get('major_stars',[])
        if stars:
            base += f' 主星{"+".join([MAJOR_STARS[s]["name"] for s in stars if s in MAJOR_STARS])}坐守。'
        sihua = pd.get('sihua',{})
        if sihua: base += f' 四化{",".join(f"{k}:{v}" for k,v in sihua.items())}。'
        evils = pd.get('evil_stars',[])
        if evils: base += f' 煞星{",".join([EVIL_STARS[e]["name"] for e in evils if e in EVIL_STARS])}照临。'
        return base

    def get_dalian_text(self, current_age=None):
        data = self.get_dalian_analysis(current_age)
        L=[]
        L.append('='*70); L.append('              紫 微 斗 数 · 大 限 运 势 分 析'); L.append('='*70); L.append('')
        L.append(f'[五行局] {data["ju_name"]} | 起运年龄: {data["start_age"]}岁')
        L.append(f'[大限走向] {data["gender_direction"]} | 当前约龄: {data["current_age"]}岁'); L.append('')
        for dl in data['dalian']:
            cur_mark = ' <<< 当前十载 >>>' if dl['is_current'] else ''
            L.append(f'+{"-"*64}+')
            L.append(f'| 第{dl["order"]}大限: {dl["palace_name"]}({dl["branch"]})  {dl["start_age"]}-{dl["end_age"]}岁  [{dl["fortune_level"]} {dl["fortune_score"]}分]{cur_mark}')
            L.append(f'| 宫干: {dl["stem"]}')
            ms = '/'.join(s['name'] for s in dl['major_stars'])
            L.append(f'| 主星: {ms}' if ms else '| 主星: (无主星)')
            if dl['minor_stars']: L.append(f"| 辅星: {','.join(dl['minor_stars'])}")
            if dl['evil_stars']: L.append(f"| 煞星: {','.join(dl['evil_stars'])}")
            if dl['sihua']: L.append(f"| 四化: {' | '.join(f'{k}:{v}' for k,v in dl['sihua'].items())}")
            L.append(f"| 解读: {dl['interpretation']}")
            L.append(f'+{"-"*64}+'); L.append('')
        L.append('='*70)
        return '\n'.join(L)

    # ============================================================
    # 【功能2】流年排盘
    # ============================================================

    def get_liunian_chart(self, target_year):
        year_offset = target_year - self.lunar_year
        ln_ming_offset = (year_offset * 1) % 12
        ln_ming_idx = (self.ming_palace_idx + ln_ming_offset) % 12
        yoffset = target_year - 1900
        actual_base = 36  # 1900=庚子(36)
        idx = (actual_base + yoffset) % 60
        ln_gan = HEAVENLY_STEMS[idx % 10]
        ln_branch = EARTHLY_BRANCHES[idx % 12]
        ln_ganzhi = f'{ln_gan}{ln_branch}'
        ln_sihua = SIHUA_TABLE.get(ln_gan, {})
        ln_palaces = {}
        for i in range(12):
            pidx = (ln_ming_idx + i) % 12
            orig_pname = PALACE_NAMES[pidx]; orig_pdata = self.palaces[orig_pname]
            ln_sihua_effect = {}
            for ht, sn in ln_sihua.items():
                for sk in orig_pdata['major_stars']:
                    if sk in MAJOR_STARS and MAJOR_STARS[sk]['name'] == sn: ln_sihua_effect[ht] = sn
            ln_palaces[PALACE_NAMES[i]] = {
                'original_palace': orig_pname, 'original_branch': orig_pdata['branch'],
                'branch': orig_pdata['branch'], 'major_stars': orig_pdata['major_stars'],
                'minor_stars': orig_pdata['minor_stars'], 'evil_stars': orig_pdata['evil_stars'],
                'native_sihua': orig_pdata['sihua'], 'flow_sihua': ln_sihua_effect,
            }
        tg = sum(1 for p in ln_palaces.values() if any(k in p.get('flow_sihua',{}) for k in ['化禄','化权','化科']))
        tb = sum(1 for p in ln_palaces.values() if '化忌' in p.get('flow_sihua',{}))
        asc = max(5, min(100, 50 + tg*8 - tb*10))
        return {'target_year':target_year,'year_ganzhi':ln_ganzhi,'year_gan':ln_gan,
                'liunian_ming_palace':PALACE_NAMES[ln_ming_idx],
                'liunian_ming_branch':self.palaces[PALACE_NAMES[ln_ming_idx]]['branch'],
                'liunian_sihua':ln_sihua,'annual_fortune_score':asc,
                'annual_fortune_level':self._score_to_level(asc),
                'palaces':ln_palaces,
                'summary':self._gen_liunian_summary(target_year,ln_gan,ln_sihua,ln_palaces)}

    def _gen_liunian_summary(self,year,gan,sihua,palaces):
        parts=[f'{year}年流年总评:']
        gan_chars={'甲':'开创之年宜进取开拓','乙':'曲折之年需柔韧应对',
                    '丙':'光明之年利于展示自我','丁':'修炼之内内功重于外显',
                    '戊':'稳重之年根基建设优先','己':'合作之年贵人运强',
                    '庚':'变革之年旧去新来','辛':'精细之年细节定成败',
                    '壬':'奔腾之年机会多节奏快','癸':'潜藏之年韬光养晦'}
        parts.append(gan_chars.get(gan,''))
        if sihua:
            lu=next((v for k,v in sihua.items() if k=='化禄'),None)
            ji=next((v for k,v in sihua.items() if k=='化忌'),None)
            qu=next((v for k,v in sihua.items() if k=='化权'),None)
            ke=next((v for k,v in sihua.items() if k=='化科'),None)
            if lu: parts.append(f'化禄{lu}--财禄机遇所在')
            if qu: parts.append(f'化权{qu}--掌权发力方向')
            if ke: parts.append(f'化科{ke}--名声学业有利')
            if ji: parts.append(f'[!] 化忌{ji}--最大挑战')
        dangerous=[(pn,pd) for pn,pd in palaces.items() if '化忌' in pd.get('flow_sihua',{})]
        if dangerous: parts.append(f'重点注意宫位: {dangerous[0][0]}')
        return '\n  '.join(parts)

    def get_liunian_text(self,target_year):
        data=self.get_liunian_chart(target_year);L=[]
        L.append('='*70);L.append(f'           紫 微 斗 数 · {data["target_year"]}年 流 年 运 势');L.append('='*70);L.append('')
        L.append(f'[流年信息] {data["year_ganzhi"]} | 命宫: {data["liunian_ming_palace"]}({data["liunian_ming_branch"]}) | [{data["annual_fortune_level"]}]')
        L.append(f'[{data["year_gan"]}年四化]')
        for ht,sn in data['liunian_sihua'].items(): L.append(f'  {ht}: {sn}')
        L.append('');L.append('-'*70);L.append('[流年十二宫飞星]');L.append('-'*70);L.append('')
        for i in range(12):
            pn=PALACE_NAMES[i];pd=data['palaces'][pn]
            L.append(f'> {pn} <- 本命{pd["original_palace"]}({pd["original_branch"]})')
            ms=[MAJOR_STARS[s]['name'] for s in pd['major_stars'] if s in MAJOR_STARS]
            if ms: L.append(f'   主星: {" / ".join(ms)}')
            fs=pd.get('flow_sihua',{})
            if fs: L.append(f'   * 流年四化: {" | ".join(f"{k}:{v}" for k,v in fs.items())}')
            mins=[MINOR_STARS[s]['name'] for s in pd['minor_stars'] if s in MINOR_STARS]
            if mins: L.append(f'   辅星: {" ".join(mins)}')
            evls=[EVIL_STARS[s]['name'] for s in pd['evil_stars'] if s in EVIL_STARS]
            if evls: L.append(f'   [!] 煞星: {" ".join(evls)}')
            ns=pd.get('native_sihua',{})
            if ns: L.append(f'   (本命四化: {" | ".join(f"{k}:{v}" for k,v in ns.items())})')
            L.append('')
        L.append('-'*70);L.append('[流年总评]');L.append('-'*70);L.append('')
        L.append(data['summary']);L.append('');L.append('='*70)
        return '\n'.join(L)

    # ============================================================
    # 【功能3】四化飞星路径分析
    # ============================================================

    def get_feixing_analysis(self):
        year_gz=get_gan_zhi_year(self.lunar_year);year_gan=year_gz[0]
        st=SIHUA_TABLE.get(year_gan,{})
        if not st: return {'error':'无四化数据'}
        star_to_palace={}
        for pname,pdata in self.palaces.items():
            for sk in pdata['major_stars']:
                if sk in MAJOR_STARS: star_to_palace[sk]=pname
        chains=[]
        for ht,sn in st.items():
            sk=None
            for s,sd in MAJOR_STARS.items():
                if sd['name']==sn: sk=s; break
            if not sk or sk not in star_to_palace: continue
            src=star_to_palace[sk];src_br=self.palaces[src]['branch']
            src_i=PALACE_NAMES.index(src);opp=PALACE_NAMES[(src_i+6)%12]
            tri1=PALACE_NAMES[(src_i+4)%12];tri2=PALACE_NAMES[(src_i+8)%12]
            chains.append({
                'hua_type':ht,'star_name':sn,'star_key':sk,'source_palace':src,
                'source_branch':src_br,'opposite_palace':opp,'trine_1':tri1,'trine_2':tri2,
                'effects':self._gen_feixing_effects(ht,sn,src,opp,tri1,tri2),
                'path_description':f'{sn}化{ht[-1]}坐{src}({src_br}),飞入对宫{opp},照三合方{tri1},{tri2}',
                'advice':self._gen_feixing_advice(ht,sn,src),
            })
        return{'year_gan':year_gan,'chains':chains,'overall_summary':self._gen_feixing_summary(chains)}

    def _gen_feixing_effects(self,ht,sn,src,opp,t1,t2):
        m={'化禄':('财富收获','资源增加','机缘到来'),'化权':('掌控增强','地位提升','主动出击'),
           '化科':('名声传播','考试顺利','贵人出现'),'化忌':('阻碍考验','执着纠结','需要突破')}.get(ht,('影响','未知'))
        effects=[f'[本宫]{src}: {sn}化{ht[-1]}, {m[0]}于{src}']
        oe={'命宫':'自身状态直接受冲击','兄弟':'手足关系变动','夫妻':'感情波动',
            '子女':'创意有变','财帛':'钱财进出明显','疾厄':'健康信号','迁移':'外在改变',
            '仆役':'交友变化','官禄':'事业有变','田宅':'房产相关','福德':'内心波动','父母':'长辈权威影响'}
        effects.append(f'[对宫]{opp}: {oe.get(opp,"产生影响")} -- {m[1]}')
        effects.append(f'[三合]{t1}+{t2}: 间接获得{m[2]}的能量')
        if ht=='化忌':
            special={'福德':'内心最大心结!','财帛':'注意财务风险!','官禄':'事业压力!','夫妻':'感情波折!'}
            if src in special: effects.append(f'[!]特殊] 化忌在{src}宫 -- {special[src]}')
        return effects

    def _gen_feixing_advice(self,ht,sn,src):
        return{'化禄':f'{sn}化禄在{src},顺势而为把握机遇这是你的富矿区。',
               '化权':f'{sn}化权在{src},在此领域有掌控力敢决策但别强势。',
               '化科':f'{sn}化科在{src},利于学习考试展示积累口碑名声。',
               '化忌':f'[!] {sn}化忌在{src},这是你的人生课题面对它才能超越它。'}.get(ht,'')

    def _gen_feixing_summary(self,chains):
        if not chains: return ''
        P=['[四化飞星总览]']
        lus=[c for c in chains if c['hua_type']=='化禄']
        jis=[c for c in chains if c['hua_type']=='化忌']
        qus=[c for c in chains if c['hua_type']=='化权']
        kes=[c for c in chains if c['hua_type']=='化科']
        if lus: P.append(f'化禄x{len(lus)}: {", ".join(c["star_name"]+"("+c["source_palace"]+")" for c in lus)}')
        if qus: P.append(f'化权x{len(qus)}: {", ".join(c["star_name"]+"("+c["source_palace"]+")" for c in qus)}')
        if kes: P.append(f'化科x{len(kes)}: {", ".join(c["star_name"]+"("+c["source_palace"]+")" for c in kes)}')
        if jis: P.append(f'[!] 化忌x{len(jis)}: {", ".join(c["star_name"]+"("+c["source_palace"]+")" for c in jis)}')
        P.append('口诀: "禄寻踪 权寻路 科寻名 忌寻解"')
        return '\n'.join(P)

    def get_feixing_text(self):
        data=self.get_feixing_analysis();L=[]
        L.append('='*70);L.append('             紫 微 斗 数 · 四 化 飞 星 路 径 分 析');L.append('='*70);L.append('')
        icons={'化禄':'[$]','化权':'[#]','化科':'[*]','化忌':'[!]'}
        for ch in data['chains']:
            ic=icons.get(ch['hua_type'],'')
            L.append(f'+{"="*66}+')
            L.append(f'| {ic} {ch["hua_type"]}: {ch["star_name"]}')
            L.append(f'|   原宫: {ch["source_palace"]}({ch["source_branch"]})')
            L.append(f'|   飞入对宫: {ch["opposite_palace"]}')
            L.append(f'|   三合方1: {ch["trine_1"]}  2: {ch["trine_2"]}')
            L.append(f'| >> {ch["path_description"]}')
            for ef in ch['effects']: L.append(f'| . {ef}')
            L.append(f'| >> {ch["advice"]}')
            L.append(f'+{"="*66}+'); L.append('')
        if data.get('overall_summary'):
            L.append('-'*70);L.append(data['overall_summary']);L.append('')
        L.append('='*70)
        return '\n'.join(L)

    # ============================================================
    # 【功能4】宫位互照系统
    # ============================================================

    def get_huzhao_analysis(self):
        hzd={}
        for i in range(12):
            pn=PALACE_NAMES[i];pd=self.palaces[pn]
            opp_i=(i+6)%12;t1_i=(i+4)%12;t2_i=(i+8)%12
            opp_n,t1_n,t2_n=PALACE_NAMES[opp_i],PALACE_NAMES[t1_i],PALACE_NAMES[t2_i]
            opd,t1d,t2d=self.palaces[opp_n],self.palaces[t1_n],self.palaces[t2_n]
            op_mj=[MAJOR_STARS[s]['name'] for s in opd['major_stars'] if s in MAJOR_STARS]
            op_ev=[EVIL_STARS[s]['name'] for s in opd['evil_stars'] if s in EVIL_STARS]
            t1_mj=[MAJOR_STARS[s]['name'] for s in t1d['major_stars'] if s in MAJOR_STARS]
            t2_mj=[MAJOR_STARS[s]['name'] for s in t2d['major_stars'] if s in MAJOR_STARS]
            slf_mj=[MAJOR_STARS[s]['name'] for s in pd['major_stars'] if s in MAJOR_STARS]
            slf_mn=[MINOR_STARS[s]['name'] for s in pd['minor_stars'] if s in MINOR_STARS]
            slf_ev=[EVIL_STARS[s]['name'] for s in pd['evil_stars'] if s in EVIL_STARS]
            ge=len([s for s in op_mj+t1_mj+t2_mj if s in ['紫微','天府','天同','天梁','太阳','左辅','右弼','文昌','文曲','禄存']])
            be=len(op_ev)+len(t1d.get('evil_stars',[]))+len(t2d.get('evil_stars',[]))
            all_good=set(slf_mj+op_mj+t1_mj+t2_mj)
            he=not len(op_ev)==0;ns=not len(slf_mj)>0
            strg=[]
            if '紫微'in all_good and '天府'in all_good: strg.append('帝府双辉')
            if '七杀'in all_good and '破军'in all_good and '贪狼'in all_good: strg.append('杀破狼齐聚')
            if '天机'in all_good and '天同'in all_good and '天梁'in all_good: strg.append('机月同梁拱照')
            judge='';has_evil=bool(op_ev)
            if strg and not has_evil: judge=f'吉({"+".join(strg)})'
            elif len(all_good)>=5 and not has_evil: judge='吉(众星拱照)'
            elif ns and op_mj: judge='平(借星安宫)'
            elif has_evil and len(all_good)<=2: judge='偏弱(煞星干扰)'
            elif has_evil: judge='平中有凶(好坏参半)'
            elif ns: judge='偏弱(无主星)'
            else: judge='平(正常配置)'
            hzd[pn]={
                'self_branch':pd['branch'],'self_major':slf_mj,'self_minor':slf_mn,'self_evil':slf_ev,
                'opposite':{'palace':opp_n,'branch':opd['branch'],'major_shining':op_mj,'evil_shining':op_ev},
                'trine':{'palace1':t1_n,'branch1':t1d['branch'],'major1':t1_mj,
                         'palace2':t2_n,'branch2':t2d['branch'],'major2':t2_mj},
                'total_influence_count':len(slf_mj)+len(op_mj)+len(t1_mj)+len(t2_mj),
                'external_good_count':ge,'external_bad_count':be,'overall_judge':judge,
            }
        return hzd

    def get_huzhao_text(self):
        data=self.get_huzhao_analysis();L=[]
        L.append('='*70);L.append('               紫 微 斗 数 · 宫 位 互 照 全 图');L.append('='*70);L.append('')
        L.append('[图例] *=本宫自坐 o=对宫冲照 ^=三合拱照 X=外来煞星');L.append('')
        for i in range(12):
            pn=PALACE_NAMES[i];hd=data[pn]
            L.append(f'+{"-"*64}+')
            L.append(f'| {pn}宫({hd["self_branch"]}) [{hd["overall_judge"]}]')
            sm='/'.join(hd['self_major']) if hd['self_major'] else '(空)'
            L.append(f'|   * {sm}')
            if hd['self_minor']: L.append(f"|     辅: {' '.join(hd['self_minor'])}")
            if hd['self_evil']: L.append(f"|     煞: {' '.join(hd['self_evil'])}")
            opp=hd['opposite']
            if opp['major_shining'] or opp['evil_shining']:
                txt=f"|   o 对宫{opp['palace']}({opp['branch']})照入"
                if opp['major_shining']: txt+= f": {'/'.join(opp['major_shining'])}"
                if opp['evil_shining']: txt+= f'  X{"/".join(opp["evil_shining"])}'
                L.append(txt)
            tri=hd['trine'];tp=[]
            if tri['major1']: tp.append(f'{tri["palace1"]}({"/".join(tri["major1"])})')
            if tri['major2']: tp.append(f'{tri["palace2"]}({"/".join(tri["major2"])})')
            if tp: L.append(f"|   ^ 三合拱照: {' + '.join(tp)}")
            L.append(f"|   星数:{hd['total_influence_count']} 外吉:{hd['external_good_count']} 外凶:{hd['external_bad_count']}")
            L.append(f'+{"-"*64}+'); L.append('')
        L.append('-'*70);L.append('[关键互照] 命宫<->迁移(内在vs外在) | 官禄<->财帛(事业vs财运) | 夫妻<->福德(感情vs精神)');L.append('='*70)
        return '\n'.join(L)

    # ============================================================
    # 【功能4.5】自化检测 + 来因宫追溯（倪海夏《天纪》体系）
    # ============================================================

    # ---- 自化含义注解 ----
    ZIHUA_MEANINGS = {
        '自化禄': {
            'summary': '宫位散财或漏财之象',
            'description': '宫干所化之禄星即在本宫，禄气就地散逸，财禄难聚难守。',
            'ni_quote': '倪师：自化禄是散财，这个宫的能量很容易散出去，留不住。',
            'palace_effects': {
                '命宫': '本命容易散财，不爱积蓄，乐于分享但理财能力弱。',
                '财帛': '财来财去，正财难聚，宜投资流动资产而非死守。',
                '官禄': '事业心散漫，职位易变，常在高峰转折处主动放弃。',
                '夫妻': '感情随缘，不执着，容易与伴侣各过各的，缘分来去自如。',
                '田宅': '房产变动频繁，难以长期持守，易动易迁。',
                '福德': '精神追求飘忽不定，难以深入一门，心灵需要自由。',
            }
        },
        '自化权': {
            'summary': '宫位权力内耗或虚张声势',
            'description': '宫干化权之星落本宫，权力能量在内部消耗，对外显示力减弱。',
            'ni_quote': '倪师：自化权，这个宫的掌控欲很强，但往往是自己折腾自己。',
            'palace_effects': {
                '命宫': '自我管控欲强，容易独来独往，自定规则却难以影响他人。',
                '官禄': '职场上常自立门户，不服管教，宜自营。',
                '财帛': '财务上控制欲强，但可能因过度干涉而失去机会。',
                '夫妻': '婚姻中强势，容易独断专行，需学习尊重对方意见。',
            }
        },
        '自化科': {
            'summary': '宫位名声流于表面或随缘扩散',
            'description': '宫干化科之星落本宫，名声文采自然而生，但也可能随风飘散。',
            'ni_quote': '倪师：自化科最无害，名声自然散出去，但太散反而不聚焦。',
            'palace_effects': {
                '命宫': '才名自然，不刻意炫耀，有随缘气质，适合文艺创作。',
                '官禄': '专业技能扎实但可能被低估，名声慢热型。',
                '财帛': '对金钱不太计较，财路宽但散，靠才艺吃饭。',
            }
        },
        '自化忌': {
            'summary': '宫位最严重的自我消耗！',
            'description': '宫干化忌之星恰好在本宫，形成最严重的自我封锁，该宫位的能量被自我阻断。',
            'ni_quote': '倪师：自化忌是最麻烦的，这个宫把自己封起来了，越努力越受困。',
            'palace_effects': {
                '命宫': '⚠️ 命宫自化忌！自我封锁，容易自我设限、内耗严重，需要主动突破。',
                '财帛': '⚠️ 财帛自化忌！财路自我阻断，正财屡遇障碍，需靠副业或偏财。',
                '官禄': '⚠️ 官禄自化忌！事业常遭挫折，职业发展受自身阻碍，宜换赛道。',
                '夫妻': '⚠️ 夫妻自化忌！感情自我封闭，难以敞开心扉，容易无缘无故失去感情。',
                '疾厄': '⚠️ 疾厄自化忌！健康问题需格外关注，慢性病倾向，需定期检查。',
                '田宅': '⚠️ 田宅自化忌！家宅不安，家庭摩擦多，置业需谨慎。',
                '福德': '⚠️ 福德自化忌！精神内耗严重，容易焦虑抑郁，需培养排解渠道。',
            }
        },
    }

    # ---- 宫位对宫映射（用于来因宫追溯）----
    PALACE_OPPOSITE = {
        '命宫': '迁移', '迁移': '命宫',
        '兄弟': '仆役', '仆役': '兄弟',
        '夫妻': '官禄', '官禄': '夫妻',
        '子女': '田宅', '田宅': '子女',
        '财帛': '福德', '福德': '财帛',
        '疾厄': '父母', '父母': '疾厄',
    }

    # ---- 来因宫知识库 ----
    LAIYINGONG_DB = {
        '命宫': {
            'source': '父母宫',
            'meaning': '命宫的根源在父母宫——你来此世的因缘，与父母宫的能量密切相关。',
            'ni_quote': '倪师：命宫是"现在"，父母宫是"来的地方"，父母宫强，命宫得天庇。',
        },
        '兄弟': {
            'source': '命宫',
            'meaning': '兄弟宫看六亲能量，其来因在命宫——自身磁场决定身边人的能量层次。',
            'ni_quote': '倪师：你这个人的格局决定身边人的格局。',
        },
        '夫妻': {
            'source': '兄弟',
            'meaning': '夫妻宫的姻缘来因在兄弟宫——感情线的起源往往来自身边的人际圈。',
            'ni_quote': '倪师：桃花从兄弟宫来，圈子决定另一半。',
        },
        '子女': {
            'source': '夫妻',
            'meaning': '子女宫的来因在夫妻宫——子嗣缘分与婚姻质量紧密相连。',
            'ni_quote': '倪师：有好的婚姻才有好的子女缘。',
        },
        '财帛': {
            'source': '子女',
            'meaning': '财帛宫的来因在子女宫——财富的创造力来自投资、创意与下一代。',
            'ni_quote': '倪师：钱从子女宫来，投资眼光是财的根本。',
        },
        '疾厄': {
            'source': '财帛',
            'meaning': '疾厄宫的来因在财帛宫——健康与财务压力直接关联，钱多烦恼少。',
            'ni_quote': '倪师：穷人烦恼多，健康比较差，财帛好疾厄自然好转。',
        },
        '迁移': {
            'source': '疾厄',
            'meaning': '迁移宫的来因在疾厄宫——出行和外部变化的根源在于身体状态和内在调整。',
            'ni_quote': '倪师：身体好才能动，疾厄强迁移才能顺。',
        },
        '仆役': {
            'source': '迁移',
            'meaning': '仆役宫的来因在迁移宫——朋友和下属的质量取决于你走出去的能力。',
            'ni_quote': '倪师：走出去才有贵人，宅在家里朋友全是酒肉朋友。',
        },
        '官禄': {
            'source': '仆役',
            'meaning': '官禄宫的来因在仆役宫——事业的根源在于人脉，贵人助力成就仕途。',
            'ni_quote': '倪师：事业靠人，官禄的来因在仆役宫，贵人推一把抵十年努力。',
        },
        '田宅': {
            'source': '官禄',
            'meaning': '田宅宫的来因在官禄宫——家业的积累来自事业的成就。',
            'ni_quote': '倪师：先有官禄才有田宅，事业稳才能置业安家。',
        },
        '福德': {
            'source': '田宅',
            'meaning': '福德宫的来因在田宅宫——精神享受的根源在于物质基础是否稳固。',
            'ni_quote': '倪师：有恒产者有恒心，田宅稳才有福德享。',
        },
        '父母': {
            'source': '福德',
            'meaning': '父母宫的来因在福德宫——与长辈的缘分来自自身的精神修养与福德积累。',
            'ni_quote': '倪师：福德好的人，父母运也好，贵人长辈自然相助。',
        },
    }

    def get_zihua_analysis(self):
        """
        自化检测：检测各宫是否存在自化现象
        自化 = 宫干所化之某星，恰好落在本宫内
        """
        results = []

        for pname in PALACE_NAMES:
            palace = self.palaces[pname]
            stem = palace.get('stem', '')
            if not stem or stem not in SIHUA_TABLE:
                continue

            sihua_of_stem = SIHUA_TABLE[stem]  # {化禄: 星名, 化权: 星名, ...}
            palace_major_names = set(
                MAJOR_STARS[s]['name'] for s in palace.get('major_stars', []) if s in MAJOR_STARS
            )

            for hua_type, star_name in sihua_of_stem.items():
                if star_name in palace_major_names:
                    # 找到自化！
                    zihua_key = f'自化{hua_type[1:]}'  # 化禄→自化禄
                    severity = '⚠️⚠️' if '忌' in hua_type else ('⭐' if '禄' in hua_type else '•')
                    meaning_db = self.ZIHUA_MEANINGS.get(zihua_key, {})
                    palace_effect = meaning_db.get('palace_effects', {}).get(pname, meaning_db.get('description', ''))
                    results.append({
                        'palace': pname,
                        'branch': palace['branch'],
                        'stem': stem,
                        'star': star_name,
                        'hua_type': hua_type,
                        'zihua_type': zihua_key,
                        'severity': severity,
                        'summary': meaning_db.get('summary', ''),
                        'palace_effect': palace_effect,
                        'ni_quote': meaning_db.get('ni_quote', ''),
                    })

        return {
            'total': len(results),
            'has_zihua_ji': any(r['hua_type'] == '化忌' for r in results),
            'zihua_list': results,
        }

    def get_laiyingong_analysis(self):
        """
        来因宫追溯：分析各宫的来因宫，并结合本命盘能量评估
        来因宫 = 宫位的根源宫（按《天纪》十二宫因果链）
        """
        results = {}

        for pname in PALACE_NAMES:
            palace = self.palaces[pname]
            db_entry = self.LAIYINGONG_DB.get(pname, {})
            source_palace_name = db_entry.get('source', '')

            # 分析本宫状态
            self_major = [MAJOR_STARS[s]['name'] for s in palace.get('major_stars', []) if s in MAJOR_STARS]
            self_sihua = palace.get('sihua', {})
            self_evil = [EVIL_STARS[s]['name'] for s in palace.get('evil_stars', []) if s in EVIL_STARS]
            self_score = self._calc_palace_fortune_score(palace)

            # 分析来因宫状态
            source_data = {}
            if source_palace_name and source_palace_name in self.palaces:
                sp = self.palaces[source_palace_name]
                sp_major = [MAJOR_STARS[s]['name'] for s in sp.get('major_stars', []) if s in MAJOR_STARS]
                sp_sihua = sp.get('sihua', {})
                sp_evil = [EVIL_STARS[s]['name'] for s in sp.get('evil_stars', []) if s in EVIL_STARS]
                sp_score = self._calc_palace_fortune_score(sp)
                sp_has_ji = '化忌' in sp_sihua
                sp_has_lu = '化禄' in sp_sihua

                # 来因宫对本宫的影响判断
                if sp_score >= 70 and not sp_has_ji:
                    influence = '✅ 来因宫旺盛 → 本宫得天助，根基扎实'
                elif sp_has_ji:
                    influence = '⚠️ 来因宫化忌 → 本宫根源受阻，需额外努力突破'
                elif sp_score < 40:
                    influence = '⚠️ 来因宫偏弱 → 本宫发展受限，须主动经营'
                else:
                    influence = '• 来因宫平稳 → 本宫运势中等，循序渐进'

                source_data = {
                    'palace': source_palace_name,
                    'branch': sp.get('branch', ''),
                    'major_stars': sp_major,
                    'sihua': sp_sihua,
                    'evil_stars': sp_evil,
                    'score': sp_score,
                    'has_ji': sp_has_ji,
                    'has_lu': sp_has_lu,
                    'influence': influence,
                }

            results[pname] = {
                'palace': pname,
                'branch': palace.get('branch', ''),
                'self_major': self_major,
                'self_sihua': self_sihua,
                'self_evil': self_evil,
                'self_score': self_score,
                'source': source_data,
                'meaning': db_entry.get('meaning', ''),
                'ni_quote': db_entry.get('ni_quote', ''),
            }

        return results

    def get_zihua_text(self):
        """自化检测报告输出"""
        data = self.get_zihua_analysis()
        L = []
        L.append('=' * 70)
        L.append('          紫 微 斗 数 · 自 化 检 测 报 告（倪师天纪体系）')
        L.append('=' * 70)
        L.append('')

        if data['total'] == 0:
            L.append('✅ 本命盘无自化现象。各宫能量正常流通，不存在宫位自我封锁。')
        else:
            L.append(f'📊 共检测到 {data["total"]} 处自化现象{"，其中含化忌自化，需重点关注！" if data["has_zihua_ji"] else ""}')
            L.append('')

            for r in data['zihua_list']:
                sev = r['severity']
                L.append(f'+{"-" * 64}+')
                L.append(f'| {sev} {r["palace"]}宫({r["branch"]}) 宫干{r["stem"]} → {r["star"]}{r["hua_type"]} → 【{r["zihua_type"]}】')
                L.append(f'| 现象: {r["summary"]}')
                if r['palace_effect']:
                    L.append(f'| 影响: {r["palace_effect"]}')
                if r['ni_quote']:
                    L.append(f'| 📜 {r["ni_quote"]}')
                L.append(f'+{"-" * 64}+')
                L.append('')

        L.append('-' * 70)
        L.append('💡 口诀: "自化禄散财 · 自化权耗力 · 自化科浮名 · 自化忌封宫"')
        L.append('💡 倪师提醒: 自化忌是最需注意的，该宫一切努力都容易白费，需从来因宫破解。')
        L.append('=' * 70)
        return '\n'.join(L)

    def get_laiyingong_text(self, focus_palaces=None):
        """
        来因宫追溯报告输出
        focus_palaces: 指定重点分析的宫位列表，如 ['命宫', '官禄', '财帛']；为 None 则全部输出
        """
        data = self.get_laiyingong_analysis()
        L = []
        L.append('=' * 70)
        L.append('          紫 微 斗 数 · 来 因 宫 追 溯 报 告（倪师天纪体系）')
        L.append('=' * 70)
        L.append('')
        L.append('【因果链】命宫←父母←福德←田宅←官禄←仆役←迁移←疾厄←财帛←子女←夫妻←兄弟←命宫')
        L.append('')

        palaces_to_show = focus_palaces if focus_palaces else PALACE_NAMES

        for pname in palaces_to_show:
            if pname not in data:
                continue
            entry = data[pname]
            self_score = entry['self_score']
            score_level = self._score_to_level(self_score)
            self_stars = '/'.join(entry['self_major']) if entry['self_major'] else '(空宫)'
            self_sihua_str = ' '.join(f'{k}:{v}' for k, v in entry['self_sihua'].items()) if entry['self_sihua'] else '无四化'

            L.append(f'+{"=" * 64}+')
            L.append(f'| 📍 {pname}宫({entry["branch"]})  [{score_level} {self_score}分]')
            L.append(f'|    本宫主星: {self_stars}  {self_sihua_str}')
            if entry['self_evil']:
                L.append(f'|    煞星: {", ".join(entry["self_evil"])} ⚠️')

            src = entry['source']
            if src:
                src_stars = '/'.join(src['major_stars']) if src['major_stars'] else '(空宫)'
                src_sihua_str = ' '.join(f'{k}:{v}' for k, v in src['sihua'].items()) if src['sihua'] else '无四化'
                L.append(f'|')
                L.append(f'|  ↑ 来因宫: {src["palace"]}宫({src["branch"]})  [{self._score_to_level(src["score"])} {src["score"]}分]')
                L.append(f'|    来因宫主星: {src_stars}  {src_sihua_str}')
                L.append(f'|    {src["influence"]}')

            if entry['meaning']:
                L.append(f'|')
            L.append(f'|  📖 {entry["meaning"]}')
            if entry['ni_quote']:
                L.append(f'|  📜 {entry["ni_quote"]}')
            L.append(f'+{"=" * 64}+')
            L.append('')

        L.append('-' * 70)
        L.append('💡 倪师金口："每个宫位都有来处，找到来因宫才能找到问题的根源和解决之道。"')
        L.append('=' * 70)
        return '\n'.join(L)

    # ============================================================
    # 【功能5】双盘合盘/比较功能（增强版 - 倪海夏《天纪》体系）
    # ============================================================

    # ---- 十四主星夫妻宫断语库 ----
    COUPLE_PALACE_QUOTES = {
        '紫微': {
            'summary': '紫微星坐守夫妻宫，配偶尊贵、有地位，注重形象与排场。',
            'good': '配偶能力强、事业有成，能在物质与精神上给予支持。',
            'bad': '紫微入夫妻宫需左右辅星配合，否则"在野孤君"——配偶孤僻难相处。',
            'spouse_traits': '自尊心强、有领导欲，讲究面子，需要被尊重。',
            'timing': '早婚（25岁前）较难，常有晚婚倾向。',
            'ni_quote': '倪师：紫微星是帝王星，入夫妻宫者配偶非富即贵，但需防孤僻。',
        },
        '天机': {
            'summary': '天机星坐守夫妻宫，配偶聪明机智、善变好动，感情生活丰富。',
            'good': '配偶善解人意，沟通顺畅，能在智慧上相互启发。',
            'bad': '天机善变，感情不稳定，易有三角关系或聚少离多。',
            'spouse_traits': '聪明伶俐、点子多，但有时优柔寡断，变动性大。',
            'timing': '中婚（28-32岁）为宜，早婚易离。',
            'ni_quote': '倪师：天机星是智慧星，入夫妻宫者配偶聪明但善变，感情路上多波折。',
        },
        '太阳': {
            'summary': '太阳星坐守夫妻宫，配偶热情开朗、好施乐善，重名声面子。',
            'good': '男命太阴配太阳，女命太阳坐夫妻——旺夫之象。',
            'bad': '太阳化忌时，"上不见父，下不见子，中不见夫"（女命），配偶有灾祸。',
            'spouse_traits': '热心公益、乐于助人，但有时过于干涉，好为人师。',
            'timing': '婚恋时机与太阳庙旺落陷关系密切，庙旺则婚顺。',
            'ni_quote': '倪师：太阳星化忌在夫妻宫，女命那十年配偶有重大灾难。',
        },
        '武曲': {
            'summary': '武曲星坐守夫妻宫，配偶刚毅果断、务实可靠，是财星入夫妻。',
            'good': '配偶理财能力强，能积累财富，婚姻关系实际稳固。',
            'bad': '武曲为"寡宿之星"，婚姻最怕落入空亡或会照孤辰寡宿。',
            'spouse_traits': '性格刚强、不善表达情感，重承诺、做事果断。',
            'timing': '晚婚（30岁后）为宜，早婚易有婚变。',
            'ni_quote': '倪师：武曲星入夫妻宫，婚姻最怕"寡宿"，宜晚婚。',
        },
        '天同': {
            'summary': '天同星坐守夫妻宫，配偶温和福气、知足常乐，婚姻生活和谐。',
            'good': '配偶脾气好、包容心强，善于享受生活，婚姻幸福感高。',
            'bad': '天同化忌时，配偶过于懒散或身体欠佳。',
            'spouse_traits': '温文尔雅、乐观随和，不爱计较，擅长处理人际关系。',
            'timing': '早婚有利（25-28岁），婚姻稳定幸福。',
            'ni_quote': '倪师：天同星是福星，入夫妻宫者婚姻多福气，但防过于依赖。',
        },
        '廉贞': {
            'summary': '廉贞星坐守夫妻宫，桃花星入婚姻，感情丰富但复杂。',
            'good': '配偶才艺出众、魅力四射，感情热烈浪漫。',
            'bad': '廉贞为"囚星"，非生离即死别；廉贞+七杀/破军/贪狼尤凶。',
            'spouse_traits': '多才多艺、情感丰富，但占有欲强、嫉妒心重。',
            'timing': '婚期难定，早婚易出问题，晚婚（30岁后）较稳。',
            'ni_quote': '倪师：廉贞贪狼/廉贞破军在夫妻宫，不管男命女命，非生离即死别。',
        },
        '天府': {
            'summary': '天府星坐守夫妻宫，配偶稳重保守、善于理财，是财库星入婚姻。',
            'good': '婚姻关系稳定，配偶善于积蓄，家庭财务状况良好。',
            'bad': '天府保守过度，配偶可能过于计较或小气。',
            'spouse_traits': '宽容厚道、重视储蓄，做事有计划，不喜欢冒险。',
            'timing': '中婚（27-32岁）为宜，婚姻稳定。',
            'ni_quote': '倪师：天府星入夫妻宫，主生离不死别，但整体稳定。',
        },
        '太阴': {
            'summary': '太阴星坐守夫妻宫，配偶柔美细腻、财运佳，是财富星入婚姻。',
            'good': '男命得太阴为"得美妻"，配偶温柔贤淑，财运亨通。',
            'bad': '太阴化忌，"婆媳不和"，太太跟妈妈一定不对。',
            'spouse_traits': '温柔细腻、追求美感，对家居和财务敏感，有时爱钻牛角尖。',
            'timing': '婚期早晚皆可，但与太阴庙旺落陷关系密切。',
            'ni_quote': '倪师：男人的命，最怕太阴化忌，婆媳不和，太太跟妈妈一定不和。',
        },
        '贪狼': {
            'summary': '贪狼星坐守夫妻宫，桃花星入婚姻，配偶多才多艺、社交能力强。',
            'good': '配偶魅力出众、人缘好，生活丰富多彩。',
            'bad': '贪狼欲望强，外遇风险高，需防火贪/铃贪成格而一发即败。',
            'spouse_traits': '野心勃勃、交际广泛、桃花旺，对感情占有欲强。',
            'timing': '婚期难定，早婚易出问题，晚婚（30岁后）较稳。',
            'ni_quote': '倪师：贪狼星入夫妻宫，外遇风险最高，需防火贪/铃贪。',
        },
        '巨门': {
            'summary': '巨门星坐守夫妻宫，是非星入婚姻，配偶能言善辩但多口舌。',
            'good': '配偶口才好、逻辑思维强，善于谈判和辩论。',
            'bad': '巨门为"暗星"，婚姻中口舌是非多，需太阳化解。',
            'spouse_traits': '能言善辩、观察敏锐，但有时疑心重、爱翻旧账。',
            'timing': '婚期早晚皆有挑战，与太阳同宫可化解。',
            'ni_quote': '倪师：巨门星在夫妻宫，是非口舌多，需太阳星来化解。',
        },
        '天相': {
            'summary': '天相星坐守夫妻宫，辅佐星入婚姻，配偶温文尔雅、重视形象。',
            'good': '天相主"亲上加亲"，常有青梅竹马或亲戚联姻。',
            'bad': '天相受制于"财"与"印"，配偶可能过于依赖他人。',
            'spouse_traits': '温文尔雅、注重仪表，善于协调，做事有分寸。',
            'timing': '婚期适中（26-32岁），婚姻质量稳定。',
            'ni_quote': '倪师：天相星入夫妻宫，主"亲上加亲"，常有近水楼台之缘。',
        },
        '天梁': {
            'summary': '天梁星坐守夫妻宫，荫护星入婚姻，配偶正直善良、有长辈缘。',
            'good': '配偶责任心强，乐于助人，常得长辈帮助或嫁入年长对象。',
            'bad': '天梁有时好为人师，配偶可能爱说教。',
            'spouse_traits': '正直善良、有责任感，擅长照顾人，但有时过于操心。',
            'timing': '早婚晚婚皆可，配偶常比自己年长。',
            'ni_quote': '倪师：天梁星入夫妻宫，配偶责任心强，宜年纪较长者。',
        },
        '七杀': {
            'summary': '七杀星坐守夫妻宫，将星入婚姻，配偶刚毅果决、魄力十足。',
            'good': '配偶行动力强，能共同打拼事业。',
            'bad': '七杀为"孤克之星"，婚姻易有"鸳衾半冷"之象，严重克配偶。',
            'spouse_traits': '刚毅果断、魄力十足，但脾气急躁，缺乏柔情。',
            'timing': '晚婚（30岁后）为宜，早婚多有婚变。',
            'ni_quote': '倪师：如果你娶个太太是七杀入命，那你差不多毁了一半了。',
        },
        '破军': {
            'summary': '破军星坐守夫妻宫，耗星入婚姻，配偶喜欢变革、不守常规。',
            'good': '配偶创新能力强，能带来生活的新鲜感。',
            'bad': '破军婚姻破耗之力无人出其右，"水中的冢"——感情多变。',
            'spouse_traits': '喜欢变化、不拘小节，但做事反复无常，难以持久。',
            'timing': '婚期难定，晚婚（32岁后）较稳，或有再婚可能。',
            'ni_quote': '倪师：破军星入夫妻宫，婚姻破耗之力最强，宜晚婚。',
        },
    }

    # ---- 合盘分析核心方法 ----

    @staticmethod
    def hepan_compare(chart_a, chart_b):
        """
        增强版合盘分析 - 基于倪海夏《天纪》体系
        包含：双宫联参、飞化互参、婚期三层法
        """
        result = {
            # 基本信息
            'person_a': {
                'lunar_year': chart_a.lunar_year, 'gender': chart_a.gender,
                'ming_palace': chart_a.palaces['命宫']['branch'],
                'shen_palace': PALACE_NAMES[chart_a.shen_palace_idx],
                'ming_stars': [MAJOR_STARS[s]['name'] for s in chart_a.palaces['命宫']['major_stars'] if s in MAJOR_STARS],
                'fude_stars': [MAJOR_STARS[s]['name'] for s in chart_a.palaces['福德']['major_stars'] if s in MAJOR_STARS],
                'couple_stars': [MAJOR_STARS[s]['name'] for s in chart_a.palaces['夫妻']['major_stars'] if s in MAJOR_STARS],
                'year_gan': get_gan_zhi_year(chart_a.lunar_year)[0],
            },
            'person_b': {
                'lunar_year': chart_b.lunar_year, 'gender': chart_b.gender,
                'ming_palace': chart_b.palaces['命宫']['branch'],
                'shen_palace': PALACE_NAMES[chart_b.shen_palace_idx],
                'ming_stars': [MAJOR_STARS[s]['name'] for s in chart_b.palaces['命宫']['major_stars'] if s in MAJOR_STARS],
                'fude_stars': [MAJOR_STARS[s]['name'] for s in chart_b.palaces['福德']['major_stars'] if s in MAJOR_STARS],
                'couple_stars': [MAJOR_STARS[s]['name'] for s in chart_b.palaces['夫妻']['major_stars'] if s in MAJOR_STARS],
                'year_gan': get_gan_zhi_year(chart_b.lunar_year)[0],
            },
            # 核心分析
            'comparisons': {},
            'double_palace_check': {},  # 双宫联参
            'feihua_cross': {},          # 飞化互参
            'marriage_timing': {},        # 婚期判断
            'overall_score': 0,
            'overall_match': '',
            'advice': '',
        }

        # ===== 第一步：双宫联参（夫妻宫 + 福德宫）=====
        # 夫妻宫对宫映射：用于空宫借星（对宫为迁移宫）
        COUPLE_OPPOSITE = '迁移'  # 夫妻宫(未/3)的对宫是迁移宫(丑/9) 实际需按宫位索引
        for label, chart, other in [('A', chart_a, chart_b), ('B', chart_b, chart_a)]:
            couple_palace = chart.palaces['夫妻']
            fude_palace = chart.palaces['福德']

            couple_stars = [MAJOR_STARS[s]['name'] for s in couple_palace['major_stars'] if s in MAJOR_STARS]
            fude_stars = [MAJOR_STARS[s]['name'] for s in fude_palace['major_stars'] if s in MAJOR_STARS]

            # ── 空宫借星处理 ──
            borrowed_stars = []
            is_borrowed = False
            borrow_from = ''
            if not couple_stars:
                # 夫妻宫空宫，借对宫（迁移宫）主星
                opp_palace = chart.palaces.get('迁移', {})
                borrowed_stars = [MAJOR_STARS[s]['name'] for s in opp_palace.get('major_stars', []) if s in MAJOR_STARS]
                if borrowed_stars:
                    is_borrowed = True
                    borrow_from = '迁移宫'
                    couple_stars = borrowed_stars  # 用借入星做分析

            # ── 夫妻宫辅星提取 ──
            couple_minor = [MINOR_STARS[s]['name'] for s in couple_palace.get('minor_stars', []) if s in MINOR_STARS]
            couple_evil = [EVIL_STARS[s]['name'] for s in couple_palace.get('evil_stars', []) if s in EVIL_STARS]

            # 夫妻宫断语
            main_couple_star = couple_stars[0] if couple_stars else None
            couple_quote = ZiweiChart.COUPLE_PALACE_QUOTES.get(main_couple_star, {}) if main_couple_star else {}

            # 双宫联参判断
            couple_score = 50
            couple_judge = ''

            # 凶星组合检测
            danger_combos = [
                ('廉贞', '七杀'), ('廉贞', '破军'), ('廉贞', '贪狼'),
                ('七杀', '破军'),
            ]
            has_danger = any(
                (c1 in couple_stars and c2 in couple_stars) or
                (c1 in fude_stars and c2 in fude_stars)
                for c1, c2 in danger_combos
            )

            # 福德宫状态
            fude_sihua = fude_palace.get('sihua', {})
            has_fude_ji = '化忌' in fude_sihua
            has_fude_lu = '化禄' in fude_sihua

            # 辅星加分
            lucky_minors = {'左辅', '右弼', '天魁', '天钺', '文昌', '文曲'}
            lucky_minor_count = sum(1 for s in couple_minor if s in lucky_minors)
            # 天马在夫妻宫 → 远方姻缘 / 动中成婚
            has_tianma = '天马' in couple_minor
            # 红鸾/天喜
            has_hongluan = '红鸾' in couple_minor
            has_tianxi = '天喜' in couple_minor

            if has_danger:
                couple_score -= 25
                couple_judge = '⚠️ 凶格组合'
            elif has_fude_ji:
                couple_score -= 15
                couple_judge = '⚠️ 福德化忌'
            elif has_fude_lu:
                couple_score += 10
                couple_judge = '✅ 福德化禄'

            # 辅星加分
            couple_score += lucky_minor_count * 5
            if has_hongluan or has_tianxi:
                couple_score += 8
                if couple_judge:
                    couple_judge += '，桃花吉星入夫妻'
                else:
                    couple_judge = '✅ 桃花吉星入夫妻'

            # 倪师名言判断
            ni_warning = ''
            if main_couple_star in ['廉贞', '七杀', '破军']:
                ni_warning = '⚠️ ' + ZiweiChart.COUPLE_PALACE_QUOTES.get(main_couple_star, {}).get('ni_quote', '')

            result['double_palace_check'][f'person_{label.lower()}'] = {
                'couple_palace': couple_palace['branch'],
                'couple_stars': couple_stars,
                'is_borrowed': is_borrowed,
                'borrow_from': borrow_from,
                'borrowed_stars': borrowed_stars if is_borrowed else [],
                'couple_minor': couple_minor,
                'couple_evil': couple_evil,
                'has_tianma': has_tianma,
                'has_hongluan': has_hongluan or has_tianxi,
                'fude_palace': fude_palace['branch'],
                'fude_stars': fude_stars,
                'couple_quote': couple_quote.get('summary', ''),
                'ni_warning': ni_warning,
                'judge': couple_judge,
                'score_adjust': couple_score - 50,
            }

        # ===== 第二步：天作之合判断 =====
        a_couple_main = result['double_palace_check']['person_a']['couple_stars'][0] if result['double_palace_check']['person_a']['couple_stars'] else None
        b_ming_main = result['person_b']['ming_stars'][0] if result['person_b']['ming_stars'] else None
        a_ming_main = result['person_a']['ming_stars'][0] if result['person_a']['ming_stars'] else None
        b_couple_main = result['double_palace_check']['person_b']['couple_stars'][0] if result['double_palace_check']['person_b']['couple_stars'] else None

        tianzuo_he = False
        tianzuo_type = ''

        if a_couple_main and b_ming_main and a_couple_main == b_ming_main:
            tianzuo_he = True
            tianzuo_type = 'A→B单向对应'
        if b_couple_main and a_ming_main and b_couple_main == a_ming_main:
            if tianzuo_he:
                tianzuo_type = '双向天作之合'
            else:
                tianzuo_he = True
                tianzuo_type = 'B→A单向对应'

        result['tianzuo_he'] = {
            'is_match': tianzuo_he,
            'type': tianzuo_type,
            'description': '⭐ 天作之合！A方配偶星 = B方命宫主星，命中注定的一对。' if tianzuo_he and '双向' in tianzuo_type else
                          '✓ 较佳匹配，单向对应。' if tianzuo_he else
                          '普通匹配，需其他因素加分。',
        }

        # ===== 第三步：六维度匹配评分 =====
        aspects = [
            ('命宫', '性格匹配', 'ming'),
            ('官禄', '事业契合', 'guanlu'),
            ('财帛', '财运互补', 'caifu'),
            ('夫妻', '感情缘分', 'couple'),
            ('福德', '精神共鸣', 'fude'),
            ('迁移', '社交互动', 'qianyi'),
        ]
        total_score = 0

        for pnm, desc, attr in aspects:
            pa = chart_a.palaces[pnm]
            pb = chart_b.palaces[pnm]
            a_s = set(MAJOR_STARS[s]['name'] for s in pa['major_stars'] if s in MAJOR_STARS)
            b_s = set(MAJOR_STARS[s]['name'] for s in pb['major_stars'] if s in MAJOR_STARS)

            same = a_s & b_s
            cp = {('紫微', '天府'), ('天机', '天同'), ('太阳', '太阴'),
                  ('廉贞', '贪狼'), ('武曲', '天相'), ('七杀', '天梁')}
            comps = set(p for p in cp if (p[0] in a_s and p[1] in b_s) or (p[1] in a_s and p[0] in b_s))

            clp = {('七杀', '天同'), ('贪狼', '武曲'), ('巨门', '太阳'), ('廉贞', '天梁')}
            clashes = set(p for p in clp if (p[0] in a_s and p[1] in b_s) or (p[1] in a_s and p[0] in b_s))

            # 夫妻宫专项评分
            bonus = 0
            if pnm == '夫妻':
                if a_couple_main and b_ming_main and a_couple_main == b_ming_main:
                    bonus += 20
                if b_couple_main and a_ming_main and b_couple_main == a_ming_main:
                    bonus += 20
                # 福德宫双看
                fude_a_s = set(MAJOR_STARS[s]['name'] for s in chart_a.palaces['福德']['major_stars'] if s in MAJOR_STARS)
                fude_b_s = set(MAJOR_STARS[s]['name'] for s in chart_b.palaces['福德']['major_stars'] if s in MAJOR_STARS)
                if fude_a_s & fude_b_s:
                    bonus += 10

            sc = max(10, min(95, 50 + len(same) * 15 + len(comps) * 12 - len(clashes) * 18 + bonus))
            total_score += sc

            result['comparisons'][pnm] = {
                'description': desc, 'a_stars': sorted(a_s), 'b_stars': sorted(b_s),
                'same_stars': sorted(same), 'complements': [f'{p[0]}↔{p[1]}' for p in comps],
                'clashes': [f'{p[0]}!!{p[1]}' for p in clashes], 'match_score': sc,
                'match_level': chart_a._score_to_level(sc),
                'detail': ZiweiChart._gen_hepan_detail(pnm, a_s, b_s, same, comps, clashes, sc),
            }

        # ===== 第四步：飞化互参 =====
        a_year_gan = result['person_a']['year_gan']
        b_year_gan = result['person_b']['year_gan']
        a_sihua = SIHUA_TABLE.get(a_year_gan, {})
        b_sihua = SIHUA_TABLE.get(b_year_gan, {})

        feihua_results = []

        # A的四化飞入B的哪个宫位
        for hua_type, star_name in a_sihua.items():
            # 找到这颗星在A盘的位置
            src_palace = None
            for pname, pdata in chart_a.palaces.items():
                if star_name in [MAJOR_STARS[s]['name'] for s in pdata['major_stars'] if s in MAJOR_STARS]:
                    src_palace = pname
                    break

            # 飞化到B盘的影响
            if src_palace:
                # B盘各宫位的主星
                b_palace_impact = []
                for bpname, bpdata in chart_b.palaces.items():
                    b_stars = [MAJOR_STARS[s]['name'] for s in bpdata['major_stars'] if s in MAJOR_STARS]
                    if star_name in b_stars:
                        b_palace_impact.append(bpname)

                impact_desc = ''
                if hua_type == '化禄':
                    impact_desc = '正向帮助' if b_palace_impact else '增加机缘'
                elif hua_type == '化忌':
                    impact_desc = '婚姻伤害!' if '夫妻' in b_palace_impact else '带来压力'
                elif hua_type == '化权':
                    impact_desc = '主动掌控'
                elif hua_type == '化科':
                    impact_desc = '名声助力'

                feihua_results.append({
                    'from': 'A',
                    'to': 'B',
                    'hua_type': hua_type,
                    'star': star_name,
                    'from_palace': src_palace,
                    'hits_palaces': b_palace_impact,
                    'impact': impact_desc,
                })

        # B的四化飞入A的哪个宫位
        for hua_type, star_name in b_sihua.items():
            src_palace = None
            for pname, pdata in chart_b.palaces.items():
                if star_name in [MAJOR_STARS[s]['name'] for s in pdata['major_stars'] if s in MAJOR_STARS]:
                    src_palace = pname
                    break

            if src_palace:
                a_palace_impact = []
                for apname, apdata in chart_a.palaces.items():
                    a_stars = [MAJOR_STARS[s]['name'] for s in apdata['major_stars'] if s in MAJOR_STARS]
                    if star_name in a_stars:
                        a_palace_impact.append(apname)

                impact_desc = ''
                if hua_type == '化禄':
                    impact_desc = '正向帮助' if a_palace_impact else '增加机缘'
                elif hua_type == '化忌':
                    impact_desc = '婚姻伤害!' if '夫妻' in a_palace_impact else '带来压力'
                elif hua_type == '化权':
                    impact_desc = '主动掌控'
                elif hua_type == '化科':
                    impact_desc = '名声助力'

                feihua_results.append({
                    'from': 'B',
                    'to': 'A',
                    'hua_type': hua_type,
                    'star': star_name,
                    'from_palace': src_palace,
                    'hits_palaces': a_palace_impact,
                    'impact': impact_desc,
                })

        result['feihua_cross'] = {
            'a_year_gan': a_year_gan,
            'b_year_gan': b_year_gan,
            'a_sihua': a_sihua,
            'b_sihua': b_sihua,
            'results': feihua_results,
            'summary': ZiweiChart._gen_feihua_summary(feihua_results),
        }

        # ===== 第五步：婚期判断三层法 =====
        marriage_timing = ZiweiChart._gen_marriage_timing(chart_a, chart_b)
        result['marriage_timing'] = marriage_timing

        # ===== 综合评分 =====
        overall = int(total_score / len(aspects))
        # 加双宫联参分
        adjust_a = result['double_palace_check']['person_a']['score_adjust']
        adjust_b = result['double_palace_check']['person_b']['score_adjust']
        overall = max(10, min(95, overall + adjust_a + adjust_b))

        # 天作之合加分
        if tianzuo_he:
            overall = min(95, overall + 15)

        result['overall_score'] = overall
        result['match_scores'] = {'overall': overall, 'level': chart_a._score_to_level(overall)}

        if tianzuo_he and '双向' in tianzuo_type:
            result['overall_match'] = '⭐ 天作之合，命中注定！'
            result['advice'] = '命盘高度契合！双方是彼此生命中最重要的人，珍惜这段缘分，共同成长。'
        elif overall >= 80:
            result['overall_match'] = '天作之合，缘分深厚'
            result['advice'] = '命盘高度契合，珍惜关系，共同成长。'
        elif overall >= 65:
            result['overall_match'] = '相当投缘，相处和谐'
            result['advice'] = '整体匹配良好，值得深入发展。'
        elif overall >= 50:
            result['overall_match'] = '普通缘分，求同存异'
            result['advice'] = '差异存在但可包容，各自保留空间更好。'
        elif overall >= 35:
            result['overall_match'] = '缘分较浅，摩擦较多'
            result['advice'] = '差异明显，保持适当距离更好。'
        else:
            result['overall_match'] = '格格不入，不宜深交'
            result['advice'] = '命盘冲突多，建议保持距离。'

        return result

    @staticmethod
    def _gen_hepan_detail(palace, a_s, b_s, same, comps, clashes, score):
        details = []
        if palace == '命宫':
            if same: details.append(f'同见{"".join(same)}有共同语言')
            if comps: details.append(f'互补: {",".join(comps)}')
            if clashes: details.append(f'[!]冲突: {",".join(clashes)}')
        elif palace == '夫妻':
            if same: details.append(f'同星{"".join(same)}')
            if comps: details.append(f'互补: {",".join(comps)}')
            if score >= 70: details.append('缘分较好')
            elif score < 40: details.append('感情路坎坷')
            # 特别提示：夫妻宫必须看福德宫
            details.append('（须配合福德宫综合判断）')
        elif palace == '福德':
            if same: details.append(f'同星{"".join(same)}')
            if score >= 70: details.append('精神契合度高')
            elif score < 40: details.append('价值观差异大')
        elif palace == '官禄':
            if same: details.append(f'取向相似: {"".join(same)}')
            if comps: details.append(f'好搭档: {",".join(comps)}')
        elif palace == '财帛':
            if score >= 70: details.append('金钱观接近')
            elif score < 40: details.append('理财观念差异大')
        return '; '.join(details) if details else '无明显特征'

    @staticmethod
    def _gen_feihua_summary(feihua_results):
        """生成飞化互参总结"""
        if not feihua_results:
            return '无明显飞化互参影响。'

        summary = []
        harm_count = 0
        benefit_count = 0

        for r in feihua_results:
            direction = f'{r["from"]}→{r["to"]}'
            if r['hua_type'] == '化忌' and '婚姻' in r['impact']:
                harm_count += 1
                summary.append(f'⚠️ {direction} {r["star"]}化忌 → {",".join(r["hits_palaces"]) or r["from_palace"]}宫（{r["impact"]}）')
            elif r['hua_type'] == '化禄':
                benefit_count += 1

        if harm_count > 0:
            summary.insert(0, f'[!] 检测到{harm_count}处对婚姻的潜在伤害，需注意！')
        if benefit_count > 0:
            summary.append(f'✓ 有{benefit_count}处正向缘分助力。')

        return '\n  '.join(summary)

    @staticmethod
    def _gen_marriage_timing(chart_a, chart_b):
        """
        婚期判断三层法
        第一层：本命盘格局
        第二层：大限分析
        第三层：流年婚恋提示
        """
        result = {
            'layer1': {},  # 本命盘
            'layer2': {},  # 大限
            'layer3': {},  # 流年
            'overall_timing': '',
            'ni_says': [],
        }

        # ===== 第一层：本命盘格局 =====
        for label, chart in [('A', chart_a), ('B', chart_b)]:
            couple_palace = chart.palaces['夫妻']
            couple_stars = [MAJOR_STARS[s]['name'] for s in couple_palace['major_stars'] if s in MAJOR_STARS]
            couple_sihua = couple_palace.get('sihua', {})

            # 晚婚警示星
            late_marriage_stars = ['七杀', '破军', '武曲', '廉贞', '贪狼']
            has_late_marriage_star = any(s in couple_stars for s in late_marriage_stars)

            # 煞星情况
            evil_count = len(couple_palace.get('evil_stars', []))
            has_ji_in_couple = '化忌' in couple_sihua

            # 建议婚期
            timing_advice = ''
            if has_late_marriage_star:
                if '七杀' in couple_stars or '破军' in couple_stars:
                    timing_advice = '建议30岁后结婚'
                elif '武曲' in couple_stars or '廉贞' in couple_stars or '贪狼' in couple_stars:
                    timing_advice = '建议28-30岁后结婚'
            elif evil_count >= 2 or has_ji_in_couple:
                timing_advice = '建议27岁后结婚'
            else:
                timing_advice = '25-28岁结婚皆可'

            result['layer1'][f'person_{label.lower()}'] = {
                'couple_stars': couple_stars,
                'has_late_marriage_star': has_late_marriage_star,
                'evil_count': evil_count,
                'has_ji_in_couple': has_ji_in_couple,
                'timing_advice': timing_advice,
            }

        # 倪师名言
        result['ni_says'] = [
            '倪师金口："看婚姻，光看夫妻宫，大错特错，一定要同时看福德宫。"',
            '倪师金口："廉贞贪狼/廉贞破军在夫妻宫，不管男命女命，非生离即死别。"',
            '倪师金口："旺夫，一个太太完全让先生没有后顾之忧。"',
        ]

        # ===== 第二层：大限婚期分析（新增）=====
        for label, chart in [('A', chart_a), ('B', chart_b)]:
            try:
                from datetime import date as _date
                current_age = _date.today().year - chart.lunar_year
                dalian_data = chart.get_dalian_analysis(current_age=current_age)
                dalian_list = dalian_data.get('dalian', [])

                # 找到当前大限
                current_dl = next((d for d in dalian_list if d.get('is_current')), None)
                if not current_dl:
                    current_dl = dalian_list[0] if dalian_list else None
                current_order = current_dl['order'] if current_dl else 0

                # 只取当前大限及之后、适合婚恋的大限窗口
                marriage_window = []
                for dl in dalian_list:
                    if dl['order'] < current_order:
                        continue  # 跳过已过去的大限
                    pname = dl['palace_name']
                    sihua = dl.get('sihua', {})
                    evil_stars = dl.get('evil_stars', [])
                    has_ji = '化忌' in sihua
                    has_lu = '化禄' in sihua
                    # 适合婚期的大限：夫妻宫、命宫、或吉化较多的大限
                    if pname in ('夫妻', '命宫', '福德', '田宅', '父母'):
                        if pname == '夫妻':
                            quality = '⭐ 最佳婚恋大限'
                        elif has_lu and not has_ji and len(evil_stars) < 2:
                            quality = '✅ 佳'
                        elif has_ji or len(evil_stars) >= 2:
                            quality = '⚠️ 需谨慎'
                        else:
                            quality = '平'
                        marriage_window.append({
                            'order': dl['order'],
                            'palace': pname,
                            'age_range': f'{dl["start_age"]}-{dl["end_age"]}岁',
                            'is_current': dl.get('is_current', False),
                            'quality': quality,
                            'has_ji': has_ji,
                            'has_lu': has_lu,
                        })
                    if len(marriage_window) >= 4:
                        break

                current_palace = current_dl['palace_name'] if current_dl else '未知'
                current_age_range = f'{current_dl["start_age"]}-{current_dl["end_age"]}岁' if current_dl else ''
                current_quality = '吉' if current_dl and current_dl.get('fortune_score', 50) >= 60 else '平'

                result['layer2'][f'person_{label.lower()}'] = {
                    'current_dalian_palace': current_palace,
                    'current_age_range': current_age_range,
                    'current_quality': current_quality,
                    'marriage_windows': marriage_window,
                    'summary': f'当前大限走{current_palace}（{current_age_range}），婚恋运{"较旺" if current_quality == "吉" else "平稳"}。'
                }
            except Exception:
                result['layer2'][f'person_{label.lower()}'] = {'summary': '大限分析暂无数据'}

        # ===== 综合婚期建议 =====
        # 取两人中较晚的建议
        timings = []
        for v in result['layer1'].values():
            timings.append(v['timing_advice'])

        if '30岁' in str(timings):
            result['overall_timing'] = '综合建议晚婚（30岁后）为宜'
        elif '28' in str(timings):
            result['overall_timing'] = '综合建议晚婚（28-30岁后）为宜'
        elif any('27' in t for t in timings):
            result['overall_timing'] = '综合建议中婚（27岁后）为宜'
        else:
            result['overall_timing'] = '本命盘显示早婚中婚皆可'

        # 各宫位结婚情形提示
        result['layer3']['marriage_situations'] = {
            '命宫': '自己主动出击结婚',
            '夫妻宫': '正常感情发展结婚',
            '子女宫': '奉子成婚（先上车后补票）',
            '田宅宫': '因家庭、房产缘故结婚',
            '父母宫': '奉父母之命，经长辈介绍',
        }

        return result

    @staticmethod
    def get_hepan_text(result):
        """增强版合盘报告输出"""
        pa = result['person_a']
        pb = result['person_b']
        L = []

        L.append('=' * 70)
        L.append('          紫 微 斗 数 · 合 盘 比 较 报 告（倪师天纪体系）')
        L.append('=' * 70)
        L.append('')

        # ---- 基本信息 ----
        L.append(f'+{"-" * 20}+{"-" * 20}+')
        L.append(f'| A盘({pa["gender"]})              | B盘({pb["gender"]})              |')
        L.append(f'| {pa["lunar_year"]}年 命宫{pa["ming_palace"]}            | {pb["lunar_year"]}年 命宫{pb["ming_palace"]}            |')
        ma = '/'.join(pa['ming_stars']) if pa['ming_stars'] else '(空)'
        mb = '/'.join(pb['ming_stars']) if pb['ming_stars'] else '(空)'
        L.append(f'| 命宫主星: {ma:<14} | 命宫主星: {mb:<14} |')
        L.append(f'| 身宫: {pa["shen_palace"]:<17}| 身宫: {pb["shen_palace"]:<17}|')
        L.append(f'+{"-" * 20}+{"-" * 20}+')
        L.append('')

        # ---- 综合匹配度 ----
        L.append('=' * 70)
        L.append(f'[综合匹配度] {result["match_scores"]["level"]} -- {result["overall_score"]}/100分')
        L.append(f'结论: {result["overall_match"]}')
        L.append('')
        L.append(result['advice'])
        L.append('')

        # ---- 天作之合判断 ----
        tz = result['tianzuo_he']
        L.append('-' * 70)
        L.append('[天作之合判断]')
        L.append('-' * 70)
        L.append(f'匹配状态: {"⭐ 是" if tz["is_match"] else "否"}')
        L.append(f'匹配类型: {tz["type"] if tz["is_match"] else "普通匹配"}')
        L.append(f'说明: {tz["description"]}')
        L.append('')

        # ---- 双宫联参（倪师核心方法）----
        L.append('-' * 70)
        L.append('[双宫联参] 夫妻宫 + 福德宫 必须同时看！（倪师核心原则）')
        L.append('-' * 70)

        for label, data in [('A', result['double_palace_check']['person_a']), ('B', result['double_palace_check']['person_b'])]:
            L.append(f'--- {label}方命盘 ---')
            # 空宫借星展示
            if data.get('is_borrowed'):
                L.append(f'  夫妻宫({data["couple_palace"]})主星: 空宫 → 借{data["borrow_from"]}主星 {", ".join(data["borrowed_stars"])}入宫')
            else:
                L.append(f'  夫妻宫({data["couple_palace"]})主星: {", ".join(data["couple_stars"]) if data["couple_stars"] else "(空宫)"}')
            # 辅星信息
            if data.get('couple_minor'):
                minor_str = ', '.join(data['couple_minor'])
                tianma_note = ' ← 驿马：远方姻缘/动中成婚' if data.get('has_tianma') else ''
                hongluan_note = ' ← 桃花吉星' if data.get('has_hongluan') else ''
                L.append(f'  夫妻宫辅星: {minor_str}{tianma_note}{hongluan_note}')
            if data.get('couple_evil'):
                L.append(f'  夫妻宫煞星: {", ".join(data["couple_evil"])} ⚠️')
            L.append(f'  福德宫({data["fude_palace"]})主星: {", ".join(data["fude_stars"]) if data["fude_stars"] else "(空宫)"}')
            if data['couple_quote']:
                L.append(f'  夫妻宫解读: {data["couple_quote"]}')
            if data['ni_warning']:
                L.append(f'  {data["ni_warning"]}')
            if data['judge']:
                L.append(f'  综合判断: {data["judge"]}')
            L.append('')

        L.append('💡 倪师金口："看婚姻，光看夫妻宫，大错特错，一定要同时看福德宫。"')
        L.append('')

        # ---- 飞化互参 ----
        L.append('-' * 70)
        L.append('[飞化互参] 四化飞入对方命盘的影响链')
        L.append('-' * 70)
        fei = result['feihua_cross']
        L.append(f'A方（年干{fei["a_year_gan"]}）四化飞入B盘:')
        for hua_type, star in fei['a_sihua'].items():
            L.append(f'  {hua_type}: {star}')
        L.append('')
        L.append(f'B方（年干{fei["b_year_gan"]}）四化飞入A盘:')
        for hua_type, star in fei['b_sihua'].items():
            L.append(f'  {hua_type}: {star}')
        L.append('')
        if fei['results']:
            L.append('[飞化影响详情]')
            for r in fei['results']:
                direction = f'{r["from"]}→{r["to"]}'
                src = r['from_palace']
                hits = ', '.join(r['hits_palaces']) if r['hits_palaces'] else '散照（无宫直接命中）'
                icon = '⚠️' if '忌' in r['hua_type'] else ('✅' if '禄' in r['hua_type'] else '⭐')
                L.append(f'  {icon} {direction}: {r["star"]}{r["hua_type"]}（源自{src}宫）→ 命中对方{hits}宫  [{r["impact"]}]')
            if fei.get('summary'):
                L.append('')
                L.append(f'  📊 飞化总结: {fei["summary"]}')
            L.append('')

        # ---- 婚期判断 ----
        L.append('-' * 70)
        L.append('[婚期判断三层法]')
        L.append('-' * 70)
        L.append(f'【综合婚期】{result["marriage_timing"]["overall_timing"]}')
        L.append('')
        L.append('【第一层：本命盘格局】')
        for label, data in result['marriage_timing']['layer1'].items():
            lname = 'A方' if 'a' in label else 'B方'
            stars = ', '.join(data['couple_stars']) if data['couple_stars'] else '空宫(借星)'
            warning = ' ⚠️ 晚婚星' if data['has_late_marriage_star'] else ' ✅ 无晚婚星'
            ji = ' ⚠️ 化忌' if data['has_ji_in_couple'] else ''
            L.append(f'  {lname}: 夫妻宫主星={stars}{warning}{ji}')
            L.append(f'    → 建议: {data["timing_advice"]}')
        L.append('')

        # 第二层大限（新增）
        if result['marriage_timing'].get('layer2'):
            L.append('【第二层：大限分析】')
            for label, data in result['marriage_timing']['layer2'].items():
                lname = 'A方' if 'a' in label else 'B方'
                summary = data.get('summary', '')
                L.append(f'  {lname}: {summary}')
                windows = data.get('marriage_windows', [])
                if windows:
                    L.append(f'  {lname}婚恋大限窗口:')
                    for w in windows:
                        cur = ' ← 当前' if w.get('is_current') else ''
                        ji_note = ' (化忌，感情受阻)' if w.get('has_ji') else ''
                        lu_note = ' (化禄，顺遂)' if w.get('has_lu') else ''
                        L.append(f'    第{w["order"]}大限({w["age_range"]}) 走{w["palace"]} [{w["quality"]}]{ji_note}{lu_note}{cur}')
            L.append('')

        L.append('【第三层：流年结婚情形对照】')
        for situation, desc in result['marriage_timing']['layer3']['marriage_situations'].items():
            L.append(f'  流年走{situation}: {desc}')
        L.append('')

        # ---- 倪师名言 ----
        L.append('-' * 70)
        L.append('[倪师金口 · 婚姻名言]')
        for ni in result['marriage_timing']['ni_says']:
            L.append(f'  📜 {ni}')
        L.append('')

        # ---- 六维度匹配 ----
        L.append('-' * 70)
        L.append('[各维度匹配分析]')
        L.append('-' * 70)
        for pnm, c in result['comparisons'].items():
            bar = '█' * (c['match_score'] // 5) + '░' * (20 - c['match_score'] // 5)
            L.append(f'> {pnm}({c["description"]}) {c["match_score"]}分 [{c["match_level"]}]  {bar}')
            L.append(f'  A: {" / ".join(c["a_stars"]) if c["a_stars"] else "(空宫)"}')
            L.append(f'  B: {" / ".join(c["b_stars"]) if c["b_stars"] else "(空宫)"}')
            if c['same_stars']:
                L.append(f'  ✓ 同星共鸣: {" / ".join(c["same_stars"])}')
            if c['complements']:
                L.append(f'  ♥ 阴阳互补: {" / ".join(c["complements"])}')
            if c['clashes']:
                L.append(f'  ✗ 五行冲突: {" / ".join(c["clashes"])}')
            if c['detail']:
                L.append(f'  📝 解读: {c["detail"]}')
            L.append('')

        L.append('=' * 70)
        return '\n'.join(L)

    @staticmethod
    def celebrity_compare(user_chart, celeb_name, celeb_data):
        """
        用户命盘与名人命盘对比分析
        """
        sy, sm, sd = celeb_data['solar']
        # 阳历转农历（使用lunarcalendar库）
        try:
            from lunarcalendar import Converter, Solar
            sol = Solar(sy, sm, sd)
            lun = Converter.Solar2Lunar(sol)
            ly, lm, ld = lun.year, lun.month, lun.day
            leap = lun.isleap
        except ImportError:
            # 极端fallback：直接使用阳历日期（已废弃，仅容错）
            ly, lm, ld = sy, sm, sd
            leap = False
        
        celeb_chart = ZiweiChart(
            year=ly, month=lm, day=ld,
            hour=celeb_data['hour'],
            gender=celeb_data['gender'],
            leap_month=leap
        )
        
        # 1. 格局对比
        user_patterns = user_chart.detect_patterns()
        celeb_patterns = celeb_chart.detect_patterns()
        
        user_pnames = set(p['name'] for p in user_patterns)
        celeb_pnames = set(p['name'] for p in celeb_patterns)
        shared_patterns = user_pnames & celeb_pnames
        user_only = user_pnames - celeb_pnames
        celeb_only = celeb_pnames - user_pnames
        
        # 2. 星曜分布对比
        user_stars_by_palace = {}
        celeb_stars_by_palace = {}
        for pname in PALACE_NAMES:
            user_stars_by_palace[pname] = [MAJOR_STARS[s]['name'] for s in user_chart.palaces[pname].get('major_stars', []) if s in MAJOR_STARS]
            celeb_stars_by_palace[pname] = [MAJOR_STARS[s]['name'] for s in celeb_chart.palaces[pname].get('major_stars', []) if s in MAJOR_STARS]
        
        same_star_palaces = []
        diff_star_palaces = []
        for pname in PALACE_NAMES:
            if set(user_stars_by_palace[pname]) == set(celeb_stars_by_palace[pname]):
                same_star_palaces.append(pname)
            else:
                diff_star_palaces.append(pname)
        
        # 3. 四化对比
        user_year_gan = get_gan_zhi_year(user_chart.lunar_year)[0]
        celeb_year_gan = get_gan_zhi_year(celeb_chart.lunar_year)[0]
        user_sihua = SIHUA_TABLE.get(user_year_gan, {})
        celeb_sihua = SIHUA_TABLE.get(celeb_year_gan, {})
        
        # 4. 相似度评分
        score = 0
        # 格局相似(30分)
        if shared_patterns:
            score += min(len(shared_patterns) * 10, 30)
        # 同一宫位同星(40分) 
        if same_star_palaces:
            score += min(len(same_star_palaces) * 5, 40)
        # 相同四化(20分)
        same_sihua = 0
        for h in ['化禄','化权','化科','化忌']:
            if user_sihua.get(h) == celeb_sihua.get(h):
                same_sihua += 1
        score += same_sihua * 5
        # 命宫主星
        user_ming_stars = [MAJOR_STARS[s]['name'] for s in user_chart.palaces['命宫'].get('major_stars', []) if s in MAJOR_STARS]
        celeb_ming_stars = [MAJOR_STARS[s]['name'] for s in celeb_chart.palaces['命宫'].get('major_stars', []) if s in MAJOR_STARS]
        if set(user_ming_stars) & set(celeb_ming_stars):
            score += 10
        
        score = min(score, 100)
        
        return {
            'celeb_name': celeb_name,
            'celeb_desc': celeb_data['desc'],
            'celeb_highlight': celeb_data['highlight'],
            'celeb_chart': celeb_chart,
            'shared_patterns': shared_patterns,
            'user_only_patterns': user_only,
            'celeb_only_patterns': celeb_only,
            'same_star_palaces': same_star_palaces,
            'diff_star_palaces': diff_star_palaces,
            'user_ming_stars': user_ming_stars,
            'celeb_ming_stars': celeb_ming_stars,
            'user_sihua': user_sihua,
            'celeb_sihua': celeb_sihua,
            'score': score,
        }
    
    @staticmethod
    def get_celebrity_compare_text(user_chart, celeb_name=None, category=None):
        """
        生成名人命盘对比文本报告
        可指定名人名字或类别
        """
        L = []
        L.append('=' * 70)
        L.append('紫微斗数 · 名人命盘对比分析')
        L.append('=' * 70)
        L.append('')
        
        # 1. 选择名人
        if celeb_name:
            # 按名字查找
            found_cat, found_data = None, None
            for cat, celebs in CELEBRITY_DATABASE.items():
                if celeb_name in celebs:
                    found_cat, found_data = cat, celebs[celeb_name]
                    break
            if not found_data:
                L.append(f'[!] 未找到名人 "{celeb_name}"')
                L.append(f'可选名人: {", ".join(sum([list(c.keys()) for c in CELEBRITY_DATABASE.values()],[]))}')
                return '\n'.join(L)
            results = [(found_cat, celeb_name, found_data)]
        elif category:
            if category not in CELEBRITY_DATABASE:
                L.append(f'[!] 未找到类别 "{category}"，可选: {", ".join(CELEBRITY_DATABASE.keys())}')
                return '\n'.join(L)
            results = [(category, name, data) for name, data in CELEBRITY_DATABASE[category].items()]
        else:
            # 默认列出所有类别供参考
            L.append('【可选名人类别】')
            L.append('')
            for cat, celebs in CELEBRITY_DATABASE.items():
                names = ' / '.join(celebs.keys())
                L.append(f'  {cat}: {names}')
            L.append('')
            L.append('用法: --compare 名人名字  或  --compare-category 类别名')
            return '\n'.join(L)
        
        # 构建命宫主星显示
        user_ming = [MAJOR_STARS[s]['name'] for s in user_chart.palaces['命宫']['major_stars'] if s in MAJOR_STARS]
        L.append(f'用户: {user_chart.lunar_year}年{user_chart.lunar_month}月{user_chart.lunar_day}日 {user_chart.hour}时 ({user_chart.gender})')
        L.append(f'用户命宫主星: {", ".join(user_ming) if user_ming else "(空宫)"}')
        L.append('')
        
        # 逐个对比
        for cat, cname, cdata in results:
            result = ZiweiChart.celebrity_compare(user_chart, cname, cdata)
            
            L.append('-' * 70)
            L.append(f'【{cat}类】{result["celeb_name"]} - {result["celeb_desc"]}')
            L.append('-' * 70)
            L.append('')
            L.append(f'🌟 名人命盘亮点: {result["celeb_highlight"]}')
            L.append('')
            
            # 格局对比
            L.append('📊 格局对比')
            L.append(f'  共同格局 ({len(result["shared_patterns"])}):')
            if result['shared_patterns']:
                for p in result['shared_patterns']:
                    L.append(f'    ✅ {p}')
            else:
                L.append('    (无共同格局)')
            L.append(f'  用户独有格局: {", ".join(result["user_only_patterns"]) if result["user_only_patterns"] else "(无)"}')
            L.append(f'  {result["celeb_name"]}独有格局: {", ".join(result["celeb_only_patterns"]) if result["celeb_only_patterns"] else "(无)"}')
            L.append('')
            
            # 命宫对比
            L.append('🔮 命宫对比')
            L.append(f'  用户命宫: {", ".join(result["user_ming_stars"])}')
            L.append(f'  {result["celeb_name"]}命宫: {", ".join(result["celeb_ming_stars"])}')
            if set(result['user_ming_stars']) & set(result['celeb_ming_stars']):
                shared = set(result['user_ming_stars']) & set(result['celeb_ming_stars'])
                L.append(f'  → 命宫共同星曜: {", ".join(shared)}')
                L.append(f'  → 你们在性格根源上有共通之处，可从TA的人生轨迹中获得启示')
            else:
                L.append(f'  → 命宫星曜完全不同，你们的人生底色不同但可互补学习')
            L.append('')
            
            # 四化对比
            L.append('🌈 四化对比')
            for h in ['化禄','化权','化科','化忌']:
                u = result['user_sihua'].get(h, '?')
                c = result['celeb_sihua'].get(h, '?')
                mark = ' ✓' if u == c else ''
                L.append(f'  {h}: 用户={u} | {result["celeb_name"]}={c}{mark}')
            L.append('')
            
            # 宫位星曜分布
            L.append(f'🏠 宫位星曜匹配度')
            L.append(f'  完全一致宫位({len(result["same_star_palaces"])}): {", ".join(result["same_star_palaces"]) if result["same_star_palaces"] else "(无)"}')
            diff_preview = ', '.join(result['diff_star_palaces'][:5])
            L.append(f'  不同宫位({len(result["diff_star_palaces"])}): {diff_preview}...')
            L.append('')
            
            # 综合评分
            L.append(f'⭐ 命盘相似度评分: {result["score"]}/100')
            if result['score'] >= 70:
                L.append('   → 高度相似！你和TA有相近的命运底色，TA的成功路径值得深度研究')
            elif result['score'] >= 40:
                L.append('   → 中等相似，部分格局和星曜分布有共通点')
            elif result['score'] >= 20:
                L.append('   → 较低相似，但差异本身就是学习价值')
            else:
                L.append('   → 几乎完全不同的人生轨迹，但可以参考TA走过的弯路')
            L.append('')
            
            # 人生启示
            L.append(f'💡 从{result["celeb_name"]}身上可以学习的:')
            if result['shared_patterns']:
                L.append(f'  1. 你们共享 "{", ".join(result["shared_patterns"])}" 格局')
                L.append(f'     TA如何在这个格局下发力的，就是你可以借鉴的核心')
            if result['same_star_palaces']:
                L.append(f'  2. {", ".join(result["same_star_palaces"])} 宫位星曜完全一致')
                L.append(f'     TA在这些领域的选择和策略，对你可能有直接参考价值')
            if result['score'] < 20:
                L.append(f'  1. 命盘差异大不代表无法学习——TA的经历可以帮你避开一些坑')
                L.append(f'  2. 观察TA在人生转折点如何决策，比模仿TA的路径更有价值')
            L.append('')
        
        L.append('=' * 70)
        L.append('> 名人命盘对比的启示不在"复制路径"，而在"看清自己的可能性边界"')
        L.append('=' * 70)
        return '\n'.join(L)

# ============================================================
# 主程序入口
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description='紫微斗数排盘系统(增强版 v3.2.0) - 基于倪海夏《天纪》体系 + 自化检测 + 来因宫追溯 + 名人对比',
        epilog='功能: --dalian(大限) --liunian N(流年) --feixing(飞星) --huzhao(互照) --patterns(格局识别) --zihua(自化) --laiyingong(来因宫) --compare(名人对比) --compare-category(类别对比)')
    parser.add_argument('--year',type=int);parser.add_argument('--month',type=int)
    parser.add_argument('--day',type=int);parser.add_argument('--hour',type=int)
    parser.add_argument('--gender',choices=['male','female'],default='male')
    parser.add_argument('--leap-month',action='store_true');parser.add_argument('--solar',type=str)
    parser.add_argument('--json',action='store_true')
    parser.add_argument('--patterns',action='store_true')
    parser.add_argument('--dalian',action='store_true')
    parser.add_argument('--liunian',type=int);parser.add_argument('--feixing',action='store_true')
    parser.add_argument('--huzhao',action='store_true')
    parser.add_argument('--zihua',action='store_true',help='自化检测：找出各宫宫干自化现象')
    parser.add_argument('--laiyingong',action='store_true',help='来因宫追溯：分析各宫的根源宫')
    parser.add_argument('--laiyingong-focus',nargs='+',default=None,
                        metavar='宫位',help='指定来因宫重点分析宫位，如: --laiyingong-focus 命宫 官禄 财帛')
    parser.add_argument('--hepan-yearb',type=int);parser.add_argument('--hepan-monthb',type=int)
    parser.add_argument('--hepan-dayb',type=int);parser.add_argument('--hepan-hourb',type=int,default=6)
    parser.add_argument('--hepan-genderb',choices=['male','female'],default='female')
    parser.add_argument('--compare',type=str,default=None,help='名人命盘对比，指定名人名字，如: --compare 马云')
    parser.add_argument('--compare-category',type=str,default=None,help='按类别对比，如: --compare-category 商业')
    parser.add_argument('--compare-list',action='store_true',help='列出所有可选名人')
    parser.add_argument('--age',type=int,default=None)
    args = parser.parse_args()
    try:
        # 仅列出名人
        if args.compare_list:
            print(ZiweiChart.get_celebrity_compare_text(None))
            return
        
        if args.solar: print('[!] 请用农历参数.'); return
        chart=ZiweiChart(year=args.year,month=args.month,day=args.day,hour=args.hour,
                         gender=args.gender,leap_month=args.leap_month)
        
        # 名人对比（两种模式：按名字或按类别）
        if args.compare or args.compare_category:
            print(ZiweiChart.get_celebrity_compare_text(
                chart, celeb_name=args.compare, category=args.compare_category))
        elif args.dalian: print(chart.get_dalian_text(current_age=args.age))
        elif args.liunian: print(chart.get_liunian_text(args.liunian))
        elif args.feixing: print(chart.get_feixing_text())
        elif args.huzhao: print(chart.get_huzhao_text())
        elif args.zihua: print(chart.get_zihua_text())
        elif args.laiyingong: print(chart.get_laiyingong_text(focus_palaces=args.laiyingong_focus))
        elif args.hepan_yearb and args.hepan_monthb and args.hepan_dayb is not None:
            cb=ZiweiChart(year=args.hepan_yearb,month=args.hepan_monthb,day=args.hepan_dayb,
                          hour=args.hepan_hourb,gender=args.hepan_genderb)
            print(ZiweiChart.get_hepan_text(ZiweiChart.hepan_compare(chart,cb)))
        elif args.json: print(chart.to_json())
        elif args.patterns: print(chart.get_patterns_text())
        else: print(chart.to_text() + chart.get_patterns_text())
    except Exception as e:
        import traceback; print(f'Error:{e}',file=sys.stderr);traceback.print_exc();sys.exit(1)

if __name__=='__main__':
    main()
