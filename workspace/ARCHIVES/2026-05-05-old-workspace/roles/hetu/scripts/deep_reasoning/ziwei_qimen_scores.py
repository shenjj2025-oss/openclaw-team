#!/usr/bin/env python3
"""
河图 · 紫微/奇门维度分析器 v1.0
完善三重交叉验证中的紫微和奇门评分能力

核心思路：
  紫微 → 十二宫星曜组合 → 五维评分
  奇门 → 用神/旺衰/门星神 → 五维评分

对接外部引擎：
  - ~/.agents/skills/ziwei-doushu/scripts/ziwei_v2.py → paipan()
  - ~/.agents/skills/qimen-dunjia/scripts/qimen_calc.py → full_qimen_calculation()
"""

from typing import Dict, List, Optional, Tuple, Any
import sys, os

# ============================================================
# 紫微维度分析
# ============================================================

ZIWEI_PATH = os.path.expanduser("~/.agents/skills/ziwei-doushu/scripts")
if ZIWEI_PATH not in sys.path:
    sys.path.insert(0, ZIWEI_PATH)

try:
    from ziwei_v2 import paipan as ziwei_paipan
    ZIWEI_OK = True
except ImportError:
    ZIWEI_OK = False

# 主星吉凶属性（中州派标准）
ZHU_XING_JIXIONG = {
    # 吉星
    "紫微": {"score": 8, "dim": "事业", "note": "帝星入位，权威显达"},
    "天机": {"score": 7, "dim": "事业", "note": "智谋之星，策划得力"},
    "太阳": {"score": 8, "dim": "人际", "note": "光明磊落，贵人扶持"},
    "武曲": {"score": 8, "dim": "财运", "note": "财帛之星，金融得力"},
    "天同": {"score": 7, "dim": "健康", "note": "福寿之星，身心和谐"},
    "廉贞": {"score": 6, "dim": "事业", "note": "次桃花，官禄主，有魄力"},
    "天府": {"score": 8, "dim": "财运", "note": "库藏之星，财源稳定"},
    "太阴": {"score": 7, "dim": "婚姻", "note": "田宅主，温柔内敛"},
    "贪狼": {"score": 5, "dim": "人际", "note": "桃花+欲望，吉凶参半"},
    "巨门": {"score": 4, "dim": "人际", "note": "口舌之星，是非之地"},
    "天相": {"score": 7, "dim": "婚姻", "note": "印绶之星，婚姻得助"},
    "天梁": {"score": 7, "dim": "健康", "note": "荫星照命，化险为夷"},
    "七杀": {"score": 5, "dim": "事业", "note": "大将之星，孤军奋战"},
    "破军": {"score": 4, "dim": "事业", "note": "破旧立新，变动极大"},
    # 辅星
    "左辅": {"score": 6, "dim": "人际", "note": "助力之星，得人相助"},
    "右弼": {"score": 6, "dim": "人际", "note": "助力之星，贵人提携"},
    "文昌": {"score": 7, "dim": "事业", "note": "文曲照命，科举成名"},
    "文曲": {"score": 7, "dim": "事业", "note": "才华横溢，技艺超群"},
    "天魁": {"score": 8, "dim": "人际", "note": "天乙贵人，绝处逢生"},
    "天钺": {"score": 7, "dim": "人际", "note": "阴贵人助，暗中得力"},
    "火星": {"score": 3, "dim": "健康", "note": "暴烈之星，易有意外"},
    "铃星": {"score": 3, "dim": "健康", "note": "暗火之星，慢性困扰"},
    "擎羊": {"score": 2, "dim": "事业", "note": "刑伤之星，是非缠身"},
    "陀罗": {"score": 2, "dim": "事业", "note": "拖延之星，事倍功半"},
    "地空": {"score": 3, "dim": "财运", "note": "财富虚空，破耗难守"},
    "地劫": {"score": 3, "dim": "财运", "note": "劫财破家，财运不稳"},
}

ZHU_XING_JIXIONG_BY_DIM = {}
for star, info in ZHU_XING_JIXIONG.items():
    d = info["dim"]
    if d not in ZHU_XING_JIXIONG_BY_DIM:
        ZHU_XING_JIXIONG_BY_DIM[d] = []
    ZHU_XING_JIXIONG_BY_DIM[d].append((star, info))


def analyze_ziwei_dimension(year: int, month: int, day: int, 
                              hour: int = 12, gender: str = "男") -> Dict:
    """
    紫微斗数五维评分分析
    
    方法：遍历十二宫的星曜，按主星/辅星/煞星的吉凶属性，
    分别计算五维得分。
    """
    if not ZIWEI_OK:
        return {"available": False, "error": "紫微引擎未加载"}
    
    try:
        result = ziwei_paipan(year, month, day, hour, gender)
    except Exception as e:
        return {"available": False, "error": str(e)}
    
    gongs = result.get("十二宫", [])
    
    # 维度评分累计
    dim_scores = {"事业": 0, "财运": 0, "健康": 0, "婚姻": 0, "人际": 0}
    dim_weights = {"事业": 0, "财运": 0, "健康": 0, "婚姻": 0, "人际": 0}
    
    for gong in gongs:
        gong_name = gong.get("宫位", "")
        # 每宫的权重（宫位越重要×1.5）
        gong_weight_map = {
            "命宫": 1.5, "财帛宫": 1.5, "官禄宫": 1.5,
            "夫妻宫": 1.5, "疾厄宫": 1.3,
            "迁移宫": 1.0, "交友宫": 1.0, "田宅宫": 1.0,
            "福德宫": 1.0, "父母宫": 0.8, "兄弟宫": 0.8, "子女宫": 0.8,
        }
        gw = gong_weight_map.get(gong_name, 1.0)
        
        # 遍历主星+辅星
        for star_type in ["主星", "辅星", "杂星"]:
            stars = gong.get(star_type, [])
            for star_name in stars:
                # 去掉四化后缀
                clean_name = star_name.split("(")[0].strip()
                info = ZHU_XING_JIXIONG.get(clean_name)
                if info:
                    dim = info["dim"]
                    dim_scores[dim] += info["score"] * gw
                    dim_weights[dim] += gw * (1.0 if star_type == "主星" else 0.7)
                else:
                    # 杂星轻度影响
                    if "煞" in clean_name or "刑" in clean_name:
                        for d in dim_scores:
                            dim_weights[d] += 0.3
                            dim_scores[d] += 3 * gw  # 煞减分
        
        # 宫位本身的吉凶判断
        if gong_name == "命宫":
            # 空宫会减弱整体能量
            if not gong.get("主星", []) and not gong.get("辅星", []):
                for d in dim_scores:
                    dim_scores[d] -= 1
    
    # 归一化到0-10分（校准版 v3 — 针对案例偏差调整）
    # 上一版研究发现紫微事业评分系统偏低（偏差-4.34）、婚姻略含混
    # 修正：让映射曲线整体上移，且事业维度的基准分提高
    dim_results = {}
    for dim in ["事业", "财运", "健康", "婚姻", "人际"]:
        w = max(dim_weights.get(dim, 1), 0.1)
        raw = dim_scores.get(dim, 0)
        avg = raw / w
        # 事业维度特调整（紫微对顶事业人物评分偏低）
        dim_bonus = 1.5 if dim == "事业" else 0.5 if dim == "人际" else 0
        # 改进映射：基准更敏感，使高分区更容易达到
        if avg <= 1:
            score = 2.0 + dim_bonus * 0.5
        elif avg < 4:
            score = 2.5 + avg * 0.5 + dim_bonus * 0.5  # 1-4 → 3-4.5
        elif avg < 10:
            score = 4.5 + (avg - 4) * 0.35 + dim_bonus  # 4-10 → 4.5-6.6
        elif avg < 20:
            score = 6.6 + (avg - 10) * 0.2 + dim_bonus  # 10-20 → 6.6-8.6
        elif avg < 35:
            score = 8.6 + (avg - 20) * 0.09 + dim_bonus  # 20-35 → 8.6-10
        else:
            score = 10.0
        score = max(1, min(10, round(score, 1)))
        dim_results[dim] = {"score": score, "level": "高" if score >= 7 else ("中" if score >= 4 else "低")}
    
    # 综合趋势
    ming_gong = result.get("命盘结构", {}).get("命宫", "?")
    sihua = result.get("四化", {})
    
    # 四化影响
    sihua_str = ", ".join(f"{star}({hua})" for hua, star in sihua.items()) if sihua else "无"
    
    return {
        "available": True,
        "ming_gong": ming_gong,
        "sihua": sihua_str,
        "dimensions": dim_results,
        "trend": {
            "trend_text": f"紫微命宫在{ming_gong}，四化{sihua_str}",
        },
    }


# ============================================================
# 奇门维度分析
# ============================================================

QIMEN_PATH = os.path.expanduser("~/.agents/skills/qimen-dunjia/scripts")
if QIMEN_PATH not in sys.path:
    sys.path.insert(0, QIMEN_PATH)

try:
    from qimen_calc import full_qimen_calculation
    QIMEN_OK = True
except ImportError:
    QIMEN_OK = False

# 八门吉凶属性
MEN_JIXIONG = {
    "休门": {"score": 8, "dim": "婚姻", "note": "休养生息，婚姻吉"},
    "生门": {"score": 9, "dim": "财运", "note": "生长之门，财运大吉"},
    "伤门": {"score": 3, "dim": "事业", "note": "伤害之门，事业受阻"},
    "杜门": {"score": 4, "dim": "事业", "note": "杜塞不通，需避让"},
    "景门": {"score": 6, "dim": "人际", "note": "文书口舌，中性偏阳"},
    "死门": {"score": 2, "dim": "健康", "note": "大凶之门，健康损"},
    "惊门": {"score": 3, "dim": "人际", "note": "惊恐之门，人际失和"},
    "开门": {"score": 9, "dim": "事业", "note": "开启之门，事业通顺"},
}

# 九星吉凶
XING_JIXIONG = {
    "天心": {"score": 8, "dim": "健康", "note": "医星，健康福"},
    "天蓬": {"score": 4, "dim": "财运", "note": "盗星，财损"},
    "天芮": {"score": 3, "dim": "健康", "note": "病星，健康损"},
    "天冲": {"score": 6, "dim": "事业", "note": "冲劲星，有行动力"},
    "天辅": {"score": 8, "dim": "人际", "note": "文星，贵人助"},
    "天禽": {"score": 7, "dim": "健康", "note": "中正之星，平稳"},
    "天英": {"score": 5, "dim": "人际", "note": "火爆之星，口舌"},
    "天柱": {"score": 4, "dim": "事业", "note": "破坏之星，不吉"},
    "天任": {"score": 7, "dim": "财运", "note": "包容之星，稳妥"},
}

# 八神吉凶
SHEN_JIXIONG = {
    "值符": {"score": 9, "dim": "事业", "note": "最吉之神，领袖格局"},
    "腾蛇": {"score": 4, "dim": "人际", "note": "虚诈之神，口舌"},
    "太阴": {"score": 7, "dim": "事业", "note": "荫护之神，暗中得助"},
    "六合": {"score": 8, "dim": "婚姻", "note": "和合之神，婚姻吉"},
    "白虎": {"score": 2, "dim": "健康", "note": "凶煞之神，血光"},
    "玄武": {"score": 3, "dim": "财运", "note": "偷盗之神，财损"},
    "九地": {"score": 6, "dim": "事业", "note": "稳厚之神，持久力"},
    "九天": {"score": 7, "dim": "事业", "note": "高远之神，发展前景大"},
}


def analyze_qimen_dimension(year: int, month: int, day: int,
                              hour: int = 8, minute: int = 0) -> Dict:
    """
    奇门遁甲五维评分分析
    
    方法：从奇门排盘中提取八门/九星/八神/地支等信息，
    按属性评分后归入五维。
    """
    if not QIMEN_OK:
        return {"available": False, "error": "奇门引擎未加载"}
    
    try:
        result = full_qimen_calculation(year, month, day, hour, minute)
    except Exception as e:
        return {"available": False, "error": str(e)}
    
    dim_scores = {"事业": 0, "财运": 0, "健康": 0, "婚姻": 0, "人际": 0}
    dim_weights = {"事业": 0, "财运": 0, "健康": 0, "婚姻": 0, "人际": 0}
    
    # 1. 八门评分
    men_pan = result.get("ren_pan", {})
    for gong_num, men_data in men_pan.items():
        try:
            _ = int(gong_num)
        except (ValueError, TypeError):
            continue
        if isinstance(men_data, dict):
            men_name = men_data.get("men", "")
            men_info = MEN_JIXIONG.get(men_name)
            if men_info:
                dim = men_info["dim"]
                dim_scores[dim] += men_info["score"]
                dim_weights[dim] += 2.0  # 八门权重高
    
    # 2. 九星评分
    star_pan = result.get("tian_pan", {}).get("star", {})
    for gong_num, star_data in star_pan.items():
        if isinstance(star_data, dict):
            star_name = star_data.get("star", "")
            xing_info = XING_JIXIONG.get(star_name)
            if xing_info:
                dim = xing_info["dim"]
                dim_scores[dim] += xing_info["score"]
                dim_weights[dim] += 1.5
    
    # 3. 八神评分
    shen_pan = result.get("shen_pan", {})
    for gong_num, shen_data in shen_pan.items():
        if isinstance(shen_data, str):
            shen_info = SHEN_JIXIONG.get(shen_data)
            if shen_info:
                dim = shen_info["dim"]
                dim_scores[dim] += shen_info["score"]
                dim_weights[dim] += 1.0
    
    # 4. 旺衰分析
    wang_shuai = result.get("wang_shuai", {})
    for gong, ws in wang_shuai.items():
        if isinstance(ws, dict) and isinstance(gong, int):
            level = ws.get("level", 5)
            if level < 3:
                # 衰则各维扣分
                for d in dim_scores:
                    dim_scores[d] -= 1
            elif level > 7:
                for d in dim_scores:
                    dim_scores[d] += 1
    
    # 归一化到0-10分（校准版 v3 — 针对奇门低估）
    # 奇门原始值：事业5-15、财运2-10、健康2-8、婚姻1-6、人际2-8
    # 权重确保事业/财运维度有足够提升
    for dim in ["健康", "婚姻", "人际"]:
        if dim_weights.get(dim, 0) < 1:
            dim_weights[dim] = 1.0
    # 保证事业/财运权重至少2.0
    if dim_weights.get("事业", 0) < 2.0:
        dim_weights["事业"] = 2.0
    if dim_weights.get("财运", 0) < 2.0:
        dim_weights["财运"] = 2.0
    
    dim_results = {}
    for dim in ["事业", "财运", "健康", "婚姻", "人际"]:
        w = max(dim_weights.get(dim, 1), 0.1)
        raw = dim_scores.get(dim, 0)
        avg = raw / w
        # 修正映射（更激进的上拉）
        if avg <= 1:
            score = 2.5
        elif avg < 3:
            score = 2.5 + avg * 0.83  # 1-3 → 3.3-5
        elif avg < 7:
            score = 5.0 + (avg - 3) * 0.75  # 3-7 → 5-8
        elif avg < 12:
            score = 8.0 + (avg - 7) * 0.4  # 7-12 → 8-10
        else:
            score = 10.0
        score = max(1, min(10, round(score, 1)))
        dim_results[dim] = {"score": score, "level": "高" if score >= 7 else ("中" if score >= 4 else "低")}
    
    # 综合判断
    gan_zhi = result.get("gan_zhi", {})
    ju_info = result.get("ju_info", {})
    yang_dun = ju_info.get("yang_dun", True)
    ju_num = ju_info.get("ju_num", 1)
    method = f"{'阳' if yang_dun else '阴'}遁{ju_num}局"
    
    # 构建干支字符串
    day_gan = gan_zhi.get('day', ['', ''])[0] if isinstance(gan_zhi.get('day'), (list,tuple)) else ''
    day_zhi = gan_zhi.get('day', ['', ''])[1] if isinstance(gan_zhi.get('day'), (list,tuple)) else ''
    hour_gan_zhi = gan_zhi.get('hour_str', '')
    gan_zhi_str = f"{day_gan}{day_zhi} {hour_gan_zhi}" if day_gan else day_gan_zhi
    
    return {
        "available": True,
        "method": method,
        "gan_zhi": gan_zhi_str,
        "dimensions": dim_results,
        "trend": {
            "trend_text": f"奇门{method}，时空能量分析完成",
        },
    }


# ============================================================
# 导出接口
# ============================================================

def get_ziwei_scores(year: int, month: int, day: int, 
                       hour: int = 12, gender: str = "男") -> Dict:
    """简化的紫微评分，供三方交叉验证调用"""
    result = analyze_ziwei_dimension(year, month, day, hour, gender)
    if not result.get("available"):
        return result
    return {
        "available": True,
        "ming_gong": result.get("ming_gong", "?"),
        "sihua": result.get("sihua", ""),
        "dimensions": {k: v["score"] for k, v in result["dimensions"].items()},
        "dim_detail": result["dimensions"],
        "trend": result["trend"],
    }


def get_qimen_scores(year: int, month: int, day: int,
                      hour: int = 8, minute: int = 0) -> Dict:
    """简化的奇门评分，供三方交叉验证调用"""
    result = analyze_qimen_dimension(year, month, day, hour, minute)
    if not result.get("available"):
        return result
    return {
        "available": True,
        "method": result.get("method", "?"),
        "gan_zhi": result.get("gan_zhi", ""),
        "dimensions": {k: v["score"] for k, v in result["dimensions"].items()},
        "dim_detail": result["dimensions"],
        "trend": result["trend"],
    }


if __name__ == "__main__":
    import json
    
    print("═══ 紫微维度测试：丘总 ═══")
    print(json.dumps(get_ziwei_scores(1990, 11, 10, 10, "男"), 
                     ensure_ascii=False, indent=2))
    print()
    print("═══ 奇门维度测试：2026-05-04 ═══")
    print(json.dumps(get_qimen_scores(2026, 5, 4, 8, 0), 
                     ensure_ascii=False, indent=2))
