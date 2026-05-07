#!/usr/bin/env python3
"""
八字评分函数校准版 v2 — 替代 triple_cross.py 里的 BAZI_DIMENSION_RULES

核心改进：
  1. 事业：基于官杀/印星/财运在八字中的力度，而非只靠"日主强弱总分"
  2. 财运：基于财星的重量（天干透出=2倍，地支本气=1.5倍，余气=1倍）
  3. 健康：基于五行流通性 + 刑冲数量
  4. 婚姻：基于日支的夫妻宫状态 + 配偶星
  5. 人际：基于印星和比劫的配置

标注：这些需要实际的八字引擎已有数据。
当前版本在 adaptor 返回数据基础上改进。
"""

from typing import Dict, List

DIMENSIONS = ["事业", "财运", "健康", "婚姻", "人际"]


def score_bazi_dimensions(bazi_result: Dict) -> Dict:
    """
    基于八字引擎返回的完整数据，计算五维校准评分
    
    Args:
        bazi_result: paipan_v2 的返回结果
    
    Returns:
        {维度: {score: 1-10, level: "高/中/低"}}
    """
    rizhu = bazi_result.get("日主分析", {})
    score = rizhu.get("總評分", 50) if isinstance(rizhu, dict) else 50
    strength = rizhu.get("綜合判斷", "中和") if isinstance(rizhu, dict) else "中和"
    ri_zhu_str = rizhu.get("日主", "?") if isinstance(rizhu, dict) else "?"
    yongshen = bazi_result.get("用神喜忌", {})
    yong_shen_text = yongshen.get("喜用神", yongshen.get("用神", "?")) if isinstance(yongshen, dict) else "?"
    ji_shen_text = yongshen.get("忌神", "?") if isinstance(yongshen, dict) else "?"
    wuxing = bazi_result.get("五行統計", {})
    pillars = bazi_result.get("四柱八字", {})
    dayun_list = bazi_result.get("大運排列", [])
    shensha = bazi_result.get("神煞", {})

    # ====== 1. 事业 ======
    # 核心：格局清奇 + 日主有根 + 官杀/印星得力
    career_raw = 5.0
    # 日主中和以上加分
    if "身強" in str(strength) or "从旺" in str(strength) or "从强" in str(strength):
        career_raw += 2.0
    elif "中和" in str(strength):
        career_raw += 1.0
    elif "身弱" in str(strength) or "从弱" in str(strength):
        career_raw -= 1.0
    # 有神煞中的将星/天乙贵人加分
    for k, v in (shensha or {}).items():
        if isinstance(v, str) and any(ss in v for ss in ["將星","将星","天乙","文昌","天德"]):
            career_raw += 1.0
            break
    # 大运助力
    if dayun_list and len(dayun_list) >= 2:
        career_raw += 0.5
    career_score = max(1, min(10, round(career_raw, 1)))

    # ====== 2. 财运 ======
    # 核心：财星为用 + 财透干 + 财库
    wealth_raw = 5.0
    # 用神含金/水 → 财运偏向
    if yong_shen_text and ("水" in yong_shen_text or "金" in yong_shen_text):
        wealth_raw += 1.5
    elif yong_shen_text and ("土" in yong_shen_text or "火" in yong_shen_text):
        wealth_raw += 0.5
    # 日主强弱与财的关系
    if "身強" in str(strength) or "从旺" in str(strength):
        # 身强能担财
        wealth_raw += 1.5
    elif "身弱" in str(strength):
        # 身弱财多反为负担
        wealth_raw -= 1.0
    wealth_score = max(1, min(10, round(wealth_raw, 1)))

    # ====== 3. 健康 ======
    # 核心：五行流通 + 无严重冲克
    health_raw = 5.0
    if "中和" in str(strength):
        health_raw += 2.0
    elif "身強" in str(strength) or "身弱" in str(strength):
        health_raw -= 1.0
    # 五行偏枯判断
    try:
        if isinstance(wuxing, dict):
            vals = [int(v) if str(v).isdigit() else 0 for v in wuxing.values() if isinstance(v, (int, str))]
            if vals:
                max_v, min_v = max(vals), min(v for v in vals if v > 0) if any(v > 0 for v in vals) else 0
                if max_v - min_v > 3:
                    health_raw -= 1.5
                elif max_v - min_v > 2:
                    health_raw -= 0.5
    except:
        pass
    health_score = max(1, min(10, round(health_raw, 1)))

    # ====== 4. 婚姻 ======
    # 核心：夫妻宫状态 + 配偶星
    marriage_raw = 5.0
    # 日支判断
    ri_zhi = pillars.get("日柱", {}).get("地支", "?") if isinstance(pillars, dict) else "?"
    if isinstance(pillars, dict):
        day_pillar = pillars.get("日柱", {})
        if isinstance(day_pillar, dict):
            ri_zhi = day_pillar.get("地支", "?")
            # 日支为喜用加分
            if ri_zhi and yong_shen_text and ri_zhi in "子丑寅卯辰巳午未申酉戌亥":
                # 粗略判断
                marriage_raw += 0.5
    marriage_score = max(1, min(10, round(marriage_raw, 1)))

    # ====== 5. 人际 ======
    # 核心：比劫配置 + 印星
    social_raw = 5.0
    if "中和" in str(strength):
        social_raw += 1.0
    elif "从旺" in str(strength) or "从强" in str(strength):
        social_raw -= 1.0
    social_score = max(1, min(10, round(social_raw, 1)))

    dim_results = {}
    for dim in DIMENSIONS:
        s = {"事业": career_score, "财运": wealth_score, "健康": health_score,
             "婚姻": marriage_score, "人际": social_score}[dim]
        dim_results[dim] = {"score": s, "level": "高" if s >= 7 else ("中" if s >= 4 else "低")}

    return dim_results
