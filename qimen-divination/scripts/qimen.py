# -*- coding: utf-8 -*-
"""
Qi Men Dun Jia Divination Tool v4.0 - CLI Version
Author: WorkBuddy | 2026-05-31
No GUI - Direct output for dialog interface
v4.0: Added TieShuSheng WangShuai + MaoShan SiHai modules
"""

from datetime import datetime

# ========== CORE DATA ==========

TG = ['甲','乙','丙','丁','戊','己','庚','辛','壬','癸']
DZ = ['子','丑','寅','卯','辰','巳','午','未','申','酉','戌','亥']

LS = {
    4: {'g':'巽','q':'巽','w':'木','f':'东南'},
    9: {'g':'离','q':'离','w':'火','f':'南'},
    2: {'g':'坤','q':'坤','w':'土','f':'西南'},
    3: {'g':'震','q':'震','w':'木','f':'东'},
    5: {'g':'中','q':'中','w':'土','f':'中'},
    7: {'g':'兑','q':'兑','w':'金','f':'西'},
    8: {'g':'艮','q':'艮','w':'土','f':'东北'},
    1: {'g':'坎','q':'坎','w':'水','f':'北'},
    6: {'g':'乾','q':'乾','w':'金','f':'西北'},
}

STARS = {
    1: ('天蓬','水','中凶'),
    2: ('天芮','土','凶'),
    3: ('天冲','木','吉'),
    4: ('天辅','木','吉'),
    5: ('天禽','土','中'),
    6: ('天心','金','大吉'),
    7: ('天柱','金','凶'),
    8: ('天任','土','吉'),
    9: ('天英','火','中凶'),
}

GATES = {
    1: ('休','中吉'), 2: ('死','大凶'),
    3: ('伤','中凶'), 4: ('杜','小凶'),
    9: ('景','中吉'), 6: ('开','大吉'),
    7: ('惊','凶'), 8: ('生','大吉'),
}

SPIRITS = ['值符','螣蛇','太阴','六合','白虎','玄武','九地','九天']

ZHI_FU_XING = {1:1, 2:2, 3:3, 4:4, 5:5, 6:6, 7:7, 8:8, 9:9}
ZHI_SHI_MEN = {1:0, 2:1, 3:2, 4:3, 5:7, 6:6, 7:5, 8:7, 9:3}

YANG_JQ = {'冬至','小寒','大寒','立春','雨水','惊蛰',
           '春分','清明','谷雨','立夏','小满','芒种'}
JQ_NAMES = ['冬至','小寒','大寒','立春','雨水','惊蛰',
            '春分','清明','谷雨','立夏','小满','芒种',
            '夏至','小暑','大暑','立秋','处暑','白露',
            '秋分','寒露','霜降','立冬','小雪','大雪']

YJ = {'冬至':1,'小寒':2,'大寒':3,'立春':4,
      '雨水':5,'惊蛰':6,'春分':7,'清明':8,
      '谷雨':9,'立夏':1,'小满':2,'芒种':3}
YINJ = {'夏至':9,'小暑':8,'大暑':7,'立秋':6,
        '处暑':5,'白露':4,'秋分':3,'寒露':2,
        '霜降':1,'立冬':9,'小雪':8,'大雪':7}

PHY = [1,2,3,4,6,7,8,9]
SYMS = ['戊','己','庚','辛','壬','癸','丁','丙']
ST_NAMES = ['天蓬','天芮','天冲','天辅','天禽','天心','天柱','天任','天英']
GATE_NAMES = ['休','死','伤','杜','景','生','惊','开']

# ========== LUNAR ==========

def lunar_date(y, m, d):
    try:
        from lunarcalendar import Converter, Solar
        sol = Solar(y, m, d)
        lun = Converter.Solar2Lunar(sol)
        s = '闰' if lun.isleap else ''
        return f"{s}{lun.month}月{lun.day}", lun.year, lun.month, lun.day, lun.isleap
    except:
        return f"{m}月{d}", y, m, d, False

# ========== JIE QI ==========

def get_jieqi(y, m, d):
    base = datetime(y, 1, 1)
    target = datetime(y, m, d)
    approx = [(1,6,0),(1,20,1),(2,4,2),(2,19,3),(3,6,4),(3,21,5),
              (4,5,6),(4,20,7),(5,6,8),(5,21,9),(6,6,10),(6,21,11),
              (7,7,12),(7,23,13),(8,8,14),(8,23,15),(9,8,16),(9,23,17),
              (10,8,18),(10,23,19),(11,7,20),(11,22,21),(12,7,22),(12,22,23)]
    best, bd = JQ_NAMES[0], 999
    for mm, dd, idx in approx:
        diff = abs((target - datetime(y, mm, dd)).days)
        if diff < bd:
            bd, best = diff, JQ_NAMES[idx]
    return best

# ========== GAN ZHI ==========

def day_gz(y, m, d):
    if m <= 2: y, m = y-1, m+12
    A = y // 100; B = 2 - A + A // 4
    JD = int(365.25*(y+4716)) + int(30.6001*(m+1)) + d + B - 1524.5
    days = int(JD - 2415021)
    si = (days + 6) % 10
    bi = (days + 0) % 12
    return TG[si], DZ[bi], si, bi

def hour_gz(dsi, hr):
    zi_map = {0:0, 5:0, 1:2, 6:2, 2:4, 7:4, 3:6, 8:6, 4:8, 9:8}
    zi = zi_map[dsi]
    bi = 0 if 23 <= hr or hr < 1 else (hr-1)//2 % 12
    si = (zi + bi) % 10
    return TG[si], DZ[bi], si, bi

# ========== PLATE CALCULATION ==========

def build_dipan(ju, yang):
    res = {}
    offset = (ju - 1) % 8
    if not yang:
        offset = (7 - offset) % 8
    for i in range(8):
        gong = PHY[(offset + i) % 8] if yang else PHY[(offset - i) % 8]
        res[gong] = SYMS[i]
    res[5] = res.get(2, '己')
    return res

def build_tianpan(zfg, ju, yang):
    res = {}
    if zfg not in PHY: zfg = PHY[0]
    zp = PHY.index(zfg)
    for i in range(9):
        pos = (zp + i) % 8 if yang else (zp - i) % 8
        gong = PHY[pos]
        if i == 4:
            res[5] = ST_NAMES[4]
        else:
            res[gong] = ST_NAMES[i]
    if 5 not in res: res[5] = ST_NAMES[4]
    return res

def build_renpan(zfg, ju, yang):
    res = {}
    if zfg not in PHY: zfg = PHY[0]
    zp = PHY.index(zfg)
    for i in range(8):
        pos = (zp + i) % 8 if yang else (zp - i) % 8
        gong = PHY[pos]
        res[gong] = GATE_NAMES[pos]
    return res

def build_shenpan(zfg, ju, yang):
    res = {}
    if zfg not in PHY: zfg = PHY[0]
    zp = PHY.index(zfg)
    for i in range(8):
        pos = (zp + i) % 8 if yang else (zp - i) % 8
        gong = PHY[pos]
        res[gong] = SPIRITS[i]
    return res

def calculate_qimen(y, m, d, hr):
    nl, ly, lm, ld, ll = lunar_date(y, m, d)
    dg, dz, dsi, dbi = day_gz(y, m, d)
    hg, hz, hsi, hbi = hour_gz(dsi, hr)

    jq = get_jieqi(y, m, d)
    yang = jq in YANG_JQ
    dun = '阳遁' if yang else '阴遁'

    jqi = JQ_NAMES.index(jq)
    base = datetime(y, 1, 1)
    target = datetime(y, m, d)
    days = (target - base).days
    yuan = (days - jqi * 15) // 5 % 3
    yname = ['上元','中元','下元'][yuan]

    if yang:
        bj = YJ.get(jq, 1)
        jo = [1,2,3,4,5,6,7,8,9]
    else:
        bj = YINJ.get(jq, 9)
        jo = [9,8,7,6,5,4,3,2,1]
    bi = jo.index(bj)
    ju = jo[(bi + yuan) % 9]
    if ju == 0: ju = 9

    liuyi = hg
    dp = build_dipan(ju, yang)
    zfg = 1
    for g, s in dp.items():
        if s == liuyi:
            zfg = g; break

    zfx = STARS[ZHI_FU_XING.get(zfg, 1)][0]
    zsm = GATE_NAMES[ZHI_SHI_MEN.get(zfg, 7)]

    tp = build_tianpan(zfg, ju, yang)
    rp = build_renpan(zfg, ju, yang)
    sp = build_shenpan(zfg, ju, yang)

    return {
        'gongli': f"{y}年{m}月{d}日 {hr:02d}:00",
        'nongli': nl,
        'rizhu': dg+dz, 'shizhu': hg+hz,
        'ri_gan': dg, 'shi_gan': hg,  # 单独天干
        'ri_zhi': dz, 'shi_zhi': hz,  # 单独地支
        'jieqi': jq, 'dun': dun, 'yuan': yname, 'ju': ju,
        'zhifugong': zfg, 'zhifuxing': zfx, 'zhishimen': zsm,
        'dipan': dp, 'tianpan': tp, 'renpan': rp, 'shenpan': sp,
    }


# ========== 铁书生旺衰判断模块 ==========

# 天干五行
GAN_WUXING = {'甲':'木','乙':'木','丙':'火','丁':'火','戊':'土','己':'土','庚':'金','辛':'金','壬':'水','癸':'水'}
# 天干阴阳
GAN_YINYANG = {'甲':'阳','乙':'阴','丙':'阳','丁':'阴','戊':'阳','己':'阴','庚':'阳','辛':'阴','壬':'阳','癸':'阴'}

def wuxing_relation(wx1, wx2):
    """五行关系：wx1对wx2的关系"""
    sheng_map = {'木':'火','火':'土','土':'金','金':'水','水':'木'}
    ke_map = {'木':'土','土':'水','水':'火','火':'金','金':'木'}
    if wx1 == wx2:
        return '帮扶'
    elif sheng_map.get(wx1) == wx2:
        return '生扶'  # 我生对方=泄气，但对方得生扶
    elif ke_map.get(wx1) == wx2:
        return '克制'
    elif sheng_map.get(wx2) == wx1:
        return '泄气'  # 对方生我=我得生扶
    elif ke_map.get(wx2) == wx1:
        return '耗散'  # 对方克我=我被克
    return '无关'

def judge_wangshuai(gan, gong):
    """
    铁书生单宫旺衰判断
    gan: 天干（如'庚'）
    gong: 宫位编号(1-9)
    返回: dict with 状态/用神/忌神
    """
    if gong == 5:
        gong = 2  # 中宫寄坤
    
    gan_wx = GAN_WUXING.get(gan, '土')
    gong_wx = LS.get(gong, {}).get('w', '土')
    
    # 计算宫位对天干的关系
    rel = wuxing_relation(gong_wx, gan_wx)
    # 宫位五行对天干五行的力量
    # 生扶/帮扶 = 天干得力；克制/泄气/耗散 = 天干失力
    
    sheng_fu = rel in ('生扶', '帮扶')
    ke_xie_hao = rel in ('克制', '泄气', '耗散')
    
    if sheng_fu and not ke_xie_hao:
        status = '从旺'
        yongshen = '生扶之物'
        jishen = '克泄耗之物'
    elif sheng_fu:
        status = '身旺'
        yongshen = '克泄耗之物'
        jishen = '生扶之物'
    elif ke_xie_hao and not sheng_fu:
        status = '从弱'
        yongshen = '克泄耗之物'
        jishen = '生扶之物'
    else:
        status = '身弱'
        yongshen = '生扶之物'
        jishen = '克泄耗之物'
    
    # 特殊：根据宫位与天干具体关系调整
    # 天干克宫位=耗散（我克者为财，耗我力气）
    # 宫位生天干=生扶（得地）
    # 宫位克天干=被制
    # 天干生宫位=泄气
    
    return {
        '天干': gan,
        '天干五行': gan_wx,
        '宫位': f"{gong}宫({LS.get(gong,{}).get('g','?')})",
        '宫位五行': gong_wx,
        '五行关系': rel,
        '旺衰状态': status,
        '用神': yongshen,
        '忌神': jishen,
    }


# ========== 茅山四害检测模块 ==========

# 六仪击刑表：天干+落宫 → 是否击刑
JIXING = {
    ('戊', 3): '戊+震宫(木克土)', ('戊', 9): '戊+离宫(火生土但戊土受木余气刑)',
    ('己', 2): '己+坤宫(土与土自刑)',
    ('庚', 3): '庚+震宫(金克木，庚金受震木反刑)',
    ('辛', 7): '辛+兑宫(金与金自刑)',
    ('壬', 4): '壬+巽宫(水生木但壬水受巽风刑)',
    ('癸', 8): '癸+艮宫(水被土克，癸受艮刑)',
}

# 天干入墓表：天干+落宫 → 墓库
RUMU = {
    ('乙', 2): '乙木入未墓(坤宫)',
    ('丙', 6): '丙火入戌墓(乾宫)',
    ('丁', 6): '丁火入戌墓(乾宫)',
    ('戊', 6): '戊土入戌墓(乾宫)',
    ('己', 2): '己土入未墓(坤宫)',
    ('庚', 8): '庚金入丑墓(艮宫)',
    ('辛', 4): '辛金入辰墓(巽宫)',
    ('壬', 4): '壬水入辰墓(巽宫)',
    ('癸', 2): '癸水入未墓(坤宫)',
}

# 旬空表：日干支所在旬 → 空亡地支
XUNKONG = {
    '甲子': ['戌','亥'], '甲戌': ['申','酉'], '甲申': ['午','未'],
    '甲午': ['辰','巳'], '甲辰': ['寅','卯'], '甲寅': ['子','丑'],
}

def get_xunkong(day_gan_idx, day_zhi_idx):
    """根据日干支查旬空"""
    # 六甲旬首：甲子、甲戌、甲申、甲午、甲辰、甲寅
    xun_starts = [(0,0), (0,10), (0,8), (0,6), (0,4), (0,2)]
    for gs, gz in xun_starts:
        diff = (day_gan_idx - gs) % 10
        zhi_in_xun = (gz + diff) % 12
        if zhi_in_xun == day_zhi_idx:
            xun_name = TG[gs] + DZ[gz]
            return XUNKONG.get(xun_name, [])
    return []

# 门五行
MEN_WUXING = {'休':'水','生':'土','伤':'木','杜':'木','景':'火','死':'土','惊':'金','开':'金'}

def check_sihai(qm_result):
    """
    茅山四害检测
    返回四害列表
    """
    sihai = []
    dp = qm_result['dipan']
    rp = qm_result['renpan']
    
    # 1. 击刑检测
    for gong in PHY:
        dp_gan = dp.get(gong, '')
        key = (dp_gan, gong)
        if key in JIXING:
            sihai.append({
                '类型': '击刑',
                '宫位': f"{gong}宫({LS[gong]['g']})",
                '天干': dp_gan,
                '详情': JIXING[key],
                '严重度': '⭐⭐⭐⭐',
                '影响': '刑罚意外、官事纠纷、伤灾',
            })
    
    # 2. 入墓检测
    for gong in PHY:
        dp_gan = dp.get(gong, '')
        key = (dp_gan, gong)
        if key in RUMU:
            sihai.append({
                '类型': '入墓',
                '宫位': f"{gong}宫({LS[gong]['g']})",
                '天干': dp_gan,
                '详情': RUMU[key],
                '严重度': '⭐⭐⭐',
                '影响': '才华受困、谋事难展、被困住',
            })
    
    # 3. 门破检测（门五行克宫五行）
    for gong in PHY:
        men_name = rp.get(gong, '')
        if men_name and men_name in MEN_WUXING:
            men_wx = MEN_WUXING[men_name]
            gong_wx = LS[gong]['w']
            ke_map = {'木':'土','土':'水','水':'火','火':'金','金':'木'}
            if ke_map.get(men_wx) == gong_wx:
                sihai.append({
                    '类型': '门破',
                    '宫位': f"{gong}宫({LS[gong]['g']})",
                    '天干': dp.get(gong, ''),
                    '详情': f'{men_name}门({men_wx})克{LS[gong]["g"]}宫({gong_wx})',
                    '严重度': '⭐⭐',
                    '影响': '事情被破坏、力量削弱',
                })
    
    # 4. 旬空检测
    ri_gan = qm_result.get('ri_gan', '')
    ri_zhi = qm_result.get('ri_zhi', '')
    if ri_gan and ri_zhi:
        ri_gi = TG.index(ri_gan) if ri_gan in TG else 0
        ri_zi = DZ.index(ri_zhi) if ri_zhi in DZ else 0
        kong = get_xunkong(ri_gi, ri_zi)
        if kong:
            for gong in PHY:
                gong_gua = LS[gong]['g']
                # 地支与宫位对应
                gong_zhi_map = {1:'子',2:'未申',3:'卯',4:'辰巳',6:'戌亥',7:'酉',8:'丑寅',9:'午'}
                gz = gong_zhi_map.get(gong, '')
                for k in kong:
                    if k in gz:
                        sihai.append({
                            '类型': '旬空',
                            '宫位': f"{gong}宫({LS[gong]['g']})",
                            '天干': dp.get(gong, ''),
                            '详情': f'旬空({k})在{gong}宫',
                            '严重度': '⭐⭐⭐⭐⭐',
                            '影响': '事情落空、不成、虚无',
                        })
    
    return sihai


if __name__ == '__main__':
    import argparse
    import sys
    
    parser = argparse.ArgumentParser(description='奇门遁甲排盘工具')
    parser.add_argument('--question', type=str, help='占卜问题（可选）')
    parser.add_argument('--datetime', type=str, help='日期时间，格式: YYYY-MM-DD HH:MM:SS')
    args = parser.parse_args()
    
    # 解析日期时间参数
    if args.datetime:
        try:
            dt = datetime.strptime(args.datetime, '%Y-%m-%d %H:%M:%S')
            year, month, day, hour = dt.year, dt.month, dt.day, dt.hour
        except ValueError:
            try:
                dt = datetime.strptime(args.datetime, '%Y-%m-%d %H:%M')
                year, month, day, hour = dt.year, dt.month, dt.day, dt.hour
            except ValueError:
                print(f"日期格式错误: {args.datetime}")
                print("请使用格式: YYYY-MM-DD HH:MM:SS 或 YYYY-MM-DD HH:MM")
                sys.exit(1)
    else:
        # 默认使用当前时间
        now = datetime.now()
        year, month, day, hour = now.year, now.month, now.day, now.hour
    
    # 如果有占卜问题，也输出一下
    if args.question:
        print(f"占卜问题: {args.question}")
        print("-" * 50)
    
    r = calculate_qimen(year, month, day, hour)
    print(f"Date: {r['gongli']}")
    print(f"Jieqi: {r['jieqi']}, Dun: {r['dun']}, Yuan: {r['yuan']}, Ju: {r['ju']}局")
    print(f"RiZhu: {r['rizhu']}, ShiZhu: {r['shizhu']}")
    print(f"ZhiFu Gong: {r['zhifugong']}, ZhiFu Xing: {r['zhifuxing']}, ZhiShi Men: {r['zhishimen']}")
    print(f"Dipan: {r['dipan']}")
    print(f"Tianpan: {r['tianpan']}")
    print(f"Renpan: {r['renpan']}")
    print(f"Shenpan: {r['shenpan']}")
    
    # 旺衰判断
    ri_gan = r.get('ri_gan', '')
    # 日干落宫：找地盘中ri_gan对应的宫位
    ri_gong = None
    for g, s in r['dipan'].items():
        if s == ri_gan:
            ri_gong = g
            break
    if ri_gan and ri_gong:
        ws = judge_wangshuai(ri_gan, ri_gong)
        print(f"\n--- 旺衰判断(铁书生法) ---")
        print(f"日干: {ws['天干']}({ws['天干五行']}) | 落宫: {ws['宫位']}({ws['宫位五行']})")
        print(f"五行关系: {ws['五行关系']} | 旺衰状态: {ws['旺衰状态']}")
        print(f"用神: {ws['用神']} | 忌神: {ws['忌神']}")
    
    # 四害检测
    sihai = check_sihai(r)
    if sihai:
        print(f"\n--- 四害检测(茅山法) ---")
        print(f"四害总数: {len(sihai)}害")
        for s in sihai:
            print(f"  [{s['类型']}] {s['宫位']} | {s['详情']} | 严重度:{s['严重度']} | 影响:{s['影响']}")
    else:
        print(f"\n--- 四害检测(茅山法) ---")
        print("四害总数: 0害（无四害）")
