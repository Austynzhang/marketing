#!/usr/bin/env python3
"""
Marketing 现代市场营销体系（四大战区 V2.0）核心财务、DPP/TCO、微步漏斗与实验计算器
（零第三方依赖，纯 Python 3 标准库）

内置 7 大实战算账与科学决策引擎：
  1. dpp-audit     : 直接产品利润（DPP）真净利瀑布核算（扣除定制、物流、账期与售后隐性消耗）
  2. tco-compare   : 总拥有成本（TCO）与风险兜底对比测算（支撑高溢价产品价值销售）
  3. funnel-9step  : 9+ 微步漏斗逐层微调乘数模拟器（超级转化率工程 CRO 算账器）
  4. ab-sample     : A/B 测试与 MVT 最小样本量及周期测算
  5. ab-eval       : A/B 试验双比例 Z 检验 + 95% 置信区间 + SRM（分流污染）卡方熔断
  6. viral-mgm     : “客户员工化” MGM 裂变系数 K-Factor 与有效 CAC 折减模拟
  7. roi-3metrics  : 终极三指标问责（潜客规模 / 销售额 / 总 ROI & 全局 MER）审计

使用示例：
  python3 营销核心财务与实验计算器.py --demo
"""

import argparse
import math
from typing import Dict, List, Tuple


def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def norm_ppf(p: float) -> float:
    if not 0.0 < p < 1.0:
        raise ValueError("概率 p 必须在 (0, 1) 区间内")
    a = [-3.969683028665376e01, 2.209460984245205e02, -2.759285104469687e02,
         1.383577518672690e02, -3.066479806614716e01, 2.506628277459239e00]
    b = [-5.447609879822406e01, 161.5858368580409, -155.6989798598866,
         66.80131188771972, -13.28068155288572]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e00,
         -2.549732539343734e00, 4.374664141464968e00, 2.938163982698783e00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e00,
         3.754408661907416e00]
    plow, phigh = 0.02425, 1.0 - 0.02425
    if p < plow:
        q = math.sqrt(-2.0 * math.log(p))
        return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / \
               ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1.0)
    if p <= phigh:
        q = p - 0.5
        r = q * q
        return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / \
               (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1.0)
    q = math.sqrt(-2.0 * math.log(1.0 - p))
    return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / \
            ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1.0)


def calc_dpp_waterfall(
    list_price: float,
    discount_rate: float,
    cogs: float,
    custom_dev_cost: float,
    warehouse_logistics: float,
    return_loss_expected: float,
    after_sales_service: float,
    payment_days: int = 60,
    annual_capital_cost: float = 0.08,
) -> Dict[str, object]:
    """模块06核心：直接产品利润（DPP）真净利瀑布核算"""
    net_revenue = list_price * (1.0 - discount_rate)
    gross_profit = net_revenue - cogs
    gross_margin_pct = (gross_profit / net_revenue * 100) if net_revenue else 0.0
    capital_carrying_cost = net_revenue * annual_capital_cost * (payment_days / 365.0)
    hidden_costs = custom_dev_cost + warehouse_logistics + return_loss_expected + after_sales_service + capital_carrying_cost
    dpp = gross_profit - hidden_costs
    dpp_margin_pct = (dpp / net_revenue * 100) if net_revenue else 0.0
    return {
        "net_invoice_price": round(net_revenue, 2),
        "accounting_gross_profit": round(gross_profit, 2),
        "accounting_gross_margin_pct": round(gross_margin_pct, 1),
        "hidden_costs_total": round(hidden_costs, 2),
        "capital_carrying_cost": round(capital_carrying_cost, 2),
        "true_dpp_profit": round(dpp, 2),
        "true_dpp_margin_pct": round(dpp_margin_pct, 1),
        "verdict": "🚨 表面高毛利、实则隐性亏损毒单（建议触发排他条款或涨价）" if dpp <= 0 else "✅ 真实正向 DPP 贡献",
    }


def compare_tco(
    our_price: float,
    our_annual_maint: float,
    our_downtime_risk_annual: float,
    comp_price: float,
    comp_annual_maint: float,
    comp_downtime_risk_annual: float,
    years: int = 3,
) -> Dict[str, float]:
    """模块06核心：我方高可靠方案 vs 竞品低价方案的总拥有成本（TCO）对比"""
    our_tco = our_price + (our_annual_maint + our_downtime_risk_annual) * years
    comp_tco = comp_price + (comp_annual_maint + comp_downtime_risk_annual) * years
    upfront_premium = our_price - comp_price
    net_tco_savings = comp_tco - our_tco
    return {
        "horizon_years": years,
        "our_upfront_premium": round(upfront_premium, 2),
        "our_total_tco": round(our_tco, 2),
        "competitor_low_price_tco": round(comp_tco, 2),
        "customer_net_tco_savings": round(net_tco_savings, 2),
        "premium_payback_months": round((upfront_premium / ((comp_annual_maint + comp_downtime_risk_annual) - (our_annual_maint + our_downtime_risk_annual))) * 12, 1)
        if ((comp_annual_maint + comp_downtime_risk_annual) - (our_annual_maint + our_downtime_risk_annual)) > 0 else -1.0,
    }


def simulate_9step_micro_funnel(
    impressions: int,
    micro_rates: List[Tuple[str, float]],
    aov: float,
    rel_step_lift: float = 0.08,
) -> Dict[str, object]:
    """模块11核心：9步微漏斗逐层微提效 8% 的乘数级爆发模拟"""
    base_conv = 1.0
    compound_conv = 1.0
    for _, r in micro_rates:
        base_conv *= r
        compound_conv *= min(r * (1.0 + rel_step_lift), 1.0)
    base_deals = impressions * base_conv
    comp_deals = impressions * compound_conv
    return {
        "micro_steps_count": len(micro_rates),
        "per_step_relative_lift_pct": round(rel_step_lift * 100, 1),
        "base_deals": round(base_deals, 1),
        "compound_deals": round(comp_deals, 1),
        "base_revenue": round(base_deals * aov, 2),
        "compound_revenue": round(comp_deals * aov, 2),
        "total_multiplier": round(comp_deals / base_deals, 2) if base_deals > 0 else 0.0,
    }


def calc_ab_sample_size(
    baseline: float,
    rel_mde: float,
    alpha: float = 0.05,
    power: float = 0.80,
    daily_traffic: int = 0,
) -> Dict[str, float]:
    p1 = baseline
    p2 = baseline * (1.0 + rel_mde)
    z_alpha = norm_ppf(1.0 - alpha / 2.0)
    z_beta = norm_ppf(power)
    p_bar = (p1 + p2) / 2.0
    num = (z_alpha * math.sqrt(2.0 * p_bar * (1.0 - p_bar)) +
           z_beta * math.sqrt(p1 * (1.0 - p1) + p2 * (1.0 - p2))) ** 2
    n_per_group = math.ceil(num / ((p2 - p1) ** 2))
    res = {
        "baseline_cr_pct": round(p1 * 100, 3),
        "target_cr_pct": round(p2 * 100, 3),
        "n_per_variant": n_per_group,
        "total_sample_2groups": n_per_group * 2,
    }
    if daily_traffic > 0:
        res["estimated_days"] = max(math.ceil((n_per_group * 2) / daily_traffic), 7)
    return res


def eval_ab_test(na: int, ca: int, nb: int, cb: int, expected_ratio: float = 0.5) -> Dict[str, object]:
    pa, pb = ca / na, cb / nb
    p_pool = (ca + cb) / (na + nb)
    se_pool = math.sqrt(p_pool * (1.0 - p_pool) * (1.0 / na + 1.0 / nb))
    z_stat = (pb - pa) / se_pool if se_pool > 0 else 0.0
    p_val = 2.0 * (1.0 - norm_cdf(abs(z_stat)))
    total = na + nb
    exp_a, exp_b = total * expected_ratio, total * (1.0 - expected_ratio)
    chi2_srm = ((na - exp_a) ** 2) / exp_a + ((nb - exp_b) ** 2) / exp_b
    srm_p = 2.0 * (1.0 - norm_cdf(math.sqrt(chi2_srm)))
    return {
        "cr_a_pct": round(pa * 100, 3),
        "cr_b_pct": round(pb * 100, 3),
        "rel_lift_pct": round(((pb - pa) / pa) * 100, 2) if pa > 0 else 0.0,
        "p_value": round(p_val, 5),
        "significant_95": p_val < 0.05,
        "srm_p_value": round(srm_p, 6),
        "srm_status": "🚨 SRM分流污染熔断！" if srm_p < 0.001 else "✅ 分流健康",
    }


def simulate_mgm_loop(seed_customers: int, advocacy_rate: float, invites_per_advocate: float, invite_cvr: float, cycles: int = 5) -> Dict[str, object]:
    """模块13核心：客户员工化与 MGM 裂变飞轮"""
    k = advocacy_rate * invites_per_advocate * invite_cvr
    cohort = [float(seed_customers)]
    for _ in range(cycles):
        cohort.append(cohort[-1] * k)
    total = sum(cohort)
    return {
        "effective_k_factor": round(k, 3),
        "seed_customers": seed_customers,
        "total_customers_after_cycles": round(total, 1),
        "organic_bonus_share_pct": round((1.0 - seed_customers / total) * 100, 1),
    }


def audit_ultimate_3_metrics(
    revenue_prev: float,
    marketing_budget_pct: float,
    qualified_leads: int,
    lead_to_win_rate: float,
    avg_deal_size: float,
    gross_margin: float,
) -> Dict[str, object]:
    """模块15核心：CMO 终极三指标问责（高潜客规模 / 销售额 / 总营销净ROI）"""
    budget = revenue_prev * marketing_budget_pct
    won_deals = qualified_leads * lead_to_win_rate
    sales_revenue = won_deals * avg_deal_size
    gross_profit = sales_revenue * gross_margin
    net_mroi = (gross_profit - budget) / budget if budget > 0 else 0.0
    mer = sales_revenue / budget if budget > 0 else 0.0
    return {
        "marketing_budget": round(budget, 2),
        "metric_1_qualified_leads": qualified_leads,
        "metric_2_sales_revenue": round(sales_revenue, 2),
        "metric_3_net_mroi_pct": round(net_mroi * 100, 1),
        "blended_mer": round(mer, 2),
        "cost_per_qualified_lead": round(budget / qualified_leads, 2) if qualified_leads else 0.0,
    }


def run_demo() -> None:
    print("=" * 72)
    print("Marketing 现代市场营销体系（四大战区 V2.0）— 7 大算账与实验引擎演示")
    print("=" * 72)

    dpp = calc_dpp_waterfall(
        list_price=10000, discount_rate=0.15, cogs=4800,
        custom_dev_cost=1500, warehouse_logistics=600,
        return_loss_expected=350, after_sales_service=1100, payment_days=120
    )
    print("\n[1] 直接产品利润（DPP）审计 (账面毛利率 vs 扣除定制/账期/售后真净利)")
    print(f"    开票净额: {dpp['net_invoice_price']} | 会计毛利: {dpp['accounting_gross_profit']} ({dpp['accounting_gross_margin_pct']}%)")
    print(f"    隐性消耗合计: {dpp['hidden_costs_total']} | 真实DPP净利: {dpp['true_dpp_profit']} ({dpp['true_dpp_margin_pct']}%) -> {dpp['verdict']}")

    tco = compare_tco(
        our_price=58000, our_annual_maint=3000, our_downtime_risk_annual=2000,
        comp_price=42000, comp_annual_maint=6500, comp_downtime_risk_annual=9500, years=3
    )
    print("\n[2] 总拥有成本（TCO）3年对比 (我方溢价 1.6万 vs 竞品低价高故障)")
    print(f"    我方3年TCO: {tco['our_total_tco']} vs 竞品3年TCO: {tco['competitor_low_price_tco']} | 为客户净省: {tco['customer_net_tco_savings']} (溢价回本: {tco['premium_payback_months']}个月)")

    fn = simulate_9step_micro_funnel(
        impressions=500_000,
        micro_rates=[
            ("1.曝光→点击", 0.035), ("2.点击→首屏完读", 0.72), ("3.首屏→滑至核心证据", 0.65),
            ("4.证据→触发前置诊断钩子", 0.25), ("5.完成钩子→留资提交", 0.45), ("6.留资→通过废线索预筛", 0.70),
            ("7.高潜线索→5分钟接通", 0.80), ("8.接通→方案演示", 0.55), ("9.演示→签约回款", 0.28),
        ],
        aov=12000,
        rel_step_lift=0.08,
    )
    print("\n[3] 9步微漏斗乘数效应 (每步仅微调相对提升 +8%)")
    print(f"    基线签约: {fn['base_deals']}单 (营收 {fn['base_revenue']}) -> 9步微调后: {fn['compound_deals']}单 (营收 {fn['compound_revenue']}, 放大 {fn['total_multiplier']} 倍!)")

    ss = calc_ab_sample_size(baseline=0.05, rel_mde=0.15, daily_traffic=2500)
    ev = eval_ab_test(na=6000, ca=300, nb=6000, cb=362)
    print(f"\n[4-5] A/B试验测算: 单组需 {ss['n_per_variant']} 样本 | 实测检验 p={ev['p_value']}, 相对提升 +{ev['rel_lift_pct']}%, {ev['srm_status']}")

    mgm = simulate_mgm_loop(seed_customers=1000, advocacy_rate=0.30, invites_per_advocate=4.0, invite_cvr=0.25)
    print(f"\n[6] 客户员工化 MGM 裂变: 有效K={mgm['effective_k_factor']} -> 1000种子裂变至 {mgm['total_customers_after_cycles']} 客户 (自来水占比 {mgm['organic_bonus_share_pct']}%)")

    m3 = audit_ultimate_3_metrics(revenue_prev=20_000_000, marketing_budget_pct=0.08, qualified_leads=1600, lead_to_win_rate=0.15, avg_deal_size=35000, gross_margin=0.55)
    print(f"\n[7] CMO 终极三指标问责: 预算={m3['marketing_budget']} | 潜客={m3['metric_1_qualified_leads']} | 销售额={m3['metric_2_sales_revenue']} | 净MROI={m3['metric_3_net_mroi_pct']}% (MER={m3['blended_mer']}x)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Marketing 四大战区 V2.0 核心算账与实验计算器")
    parser.add_argument("--demo", action="store_true", help="运行 7 大引擎全功能自检演示")
    _ = parser.parse_args()
    run_demo()
