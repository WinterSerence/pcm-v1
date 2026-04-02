# -*- coding: utf-8 -*-
"""
核心计算模块
实现需求类型判别和Tpc/ΔH联合预测算法
"""

import numpy as np
from typing import Dict, Tuple, List


class PCMCalculator:
    """
    相变材料参数计算器
    基于规则库实现需求判别和参数推荐
    """

    def __init__(self):
        """初始化计算器"""
        # 风险等级映射
        self.risk_scores = {'低': 1, '中': 2, '高': 3}
        # 优先级映射
        self.priority_scores = {'低': 1, '中': 2, '高': 3}
        # 应用场景基准焓值 (kJ/kg)
        self.scene_delta_h = {
            '道路': 200,
            '桥面': 220,
            '屋顶': 180,
            '广场': 190
        }

    def calculate_need_type(self, params: Dict) -> Tuple[str, str, float]:
        """
        计算需求类型

        参数:
            params: 输入参数字典，包含:
                - 湿滑风险等级
                - 安全优先级
                - 经济性优先级
                - 冻结期天数
                - 降雪天数

        返回:
            (需求类型, 判别依据说明, 需求得分)
        """
        # 提取参数
        risk_level = params.get('湿滑风险等级', '中')
        safety_priority = params.get('安全优先级', '中')
        economy_priority = params.get('经济性优先级', '中')
        freeze_days = params.get('冻结期天数', 60)
        snow_days = params.get('降雪天数', 20)

        # 计算各项得分
        risk_score = self.risk_scores.get(risk_level, 2)
        safety_score = self.priority_scores.get(safety_priority, 2)
        # 经济优先级反向计算：经济优先级越高，需求强度越低
        economy_score = 4 - self.priority_scores.get(economy_priority, 2)

        # 冻结期天数归一化得分 (0-100天映射到1-3分)
        freeze_score = min(3, max(1, 1 + freeze_days / 50))

        # 加权计算总得分
        # 权重：风险0.3，安全0.3，经济0.2，冻结期0.2
        total_score = (
            risk_score * 0.3 +
            safety_score * 0.3 +
            economy_score * 0.2 +
            freeze_score * 0.2
        ) * 33.33  # 归一化到100分制

        # 判别需求类型
        if total_score < 40:
            need_type = '基础型'
            need_desc = '基础防护需求，适用于低温风险较低、安全要求适中的场景'
        elif total_score < 70:
            need_type = '标准型'
            need_desc = '标准防护需求，适用于中等风险和常规安全要求的场景'
        else:
            need_type = '强化型'
            need_desc = '强化防护需求，适用于高风险、高安全要求的严苛场景'

        # 生成详细的判别依据
        reasoning = f"""【判别依据】
• 湿滑风险等级：{risk_level}（得分：{risk_score}/3，权重30%）
• 安全优先级：{safety_priority}（得分：{safety_score}/3，权重30%）
• 经济性优先级：{economy_priority}（反向得分：{economy_score}/3，权重20%）
• 冻结期天数：{freeze_days}天（得分：{freeze_score:.2f}/3，权重20%）

综合得分：{total_score:.1f}分

【需求类型】：{need_type}
{need_desc}"""

        return need_type, reasoning, total_score

    def calculate_tpc(
        self,
        params: Dict,
        need_type: str,
        safety_factor: float = 1.0,
        environment_factor: float = 1.0
    ) -> Tuple[float, Tuple[float, float], str]:
        """
        计算目标相变温度Tpc

        参数:
            params: 输入参数字典
            need_type: 需求类型
            safety_factor: 安全修正系数 (0.8-1.2)
            environment_factor: 环境修正系数 (0.8-1.2)

        返回:
            (推荐值, (区间下限, 区间上限), 影响因素说明)
        """
        # 提取参数
        min_temp = params.get('冬季极端最低气温', -15.0)
        avg_temp = params.get('冬季平均气温', -5.0)
        freeze_days = params.get('冻结期天数', 60)

        # 计算Tpc基准值
        # 权重：平均气温0.6，极端最低气温0.4
        tpc_base = avg_temp * 0.6 + min_temp * 0.4

        # 应用修正系数
        tpc = tpc_base * safety_factor * environment_factor

        # 根据需求类型确定区间宽度
        interval_map = {
            '基础型': 2.0,
            '标准型': 1.5,
            '强化型': 1.0
        }
        interval_width = interval_map.get(need_type, 1.5)

        # 计算推荐区间
        tpc_range = (tpc - interval_width, tpc + interval_width)

        # 生成影响因素说明
        factors = f"""【Tpc影响因素贡献分析】
1. 冬季平均气温 ({avg_temp}℃): 贡献度 60%
   → 基准贡献值: {avg_temp * 0.6:.2f}℃

2. 冬季极端最低气温 ({min_temp}℃): 贡献度 40%
   → 基准贡献值: {min_temp * 0.4:.2f}℃

3. 冻结期天数 ({freeze_days}天): 影响区间宽度
   → 需求类型为{need_type}，区间宽度±{interval_width}℃

4. 修正系数影响:
   → 安全修正系数: {safety_factor:.2f}
   → 环境修正系数: {environment_factor:.2f}
   → 综合修正: {(safety_factor * environment_factor):.2f}

基准值: {tpc_base:.2f}℃
修正后推荐值: {tpc:.2f}℃
推荐区间: {tpc_range[0]:.2f} ~ {tpc_range[1]:.2f}℃"""

        return tpc, tpc_range, factors

    def calculate_delta_h(
        self,
        params: Dict,
        need_type: str,
        safety_factor: float = 1.0,
        economy_factor: float = 1.0
    ) -> Tuple[float, Tuple[float, float], str]:
        """
        计算目标相变焓值ΔH

        参数:
            params: 输入参数字典
            need_type: 需求类型
            safety_factor: 安全修正系数 (0.8-1.2)
            economy_factor: 经济修正系数 (0.8-1.2)

        返回:
            (推荐值, (区间下限, 区间上限), 影响因素说明)
        """
        # 提取参数
        scene = params.get('应用场景', '道路')
        freeze_days = params.get('冻结期天数', 60)
        risk_level = params.get('湿滑风险等级', '中')

        # 获取应用场景基准焓值
        delta_h_base = self.scene_delta_h.get(scene, 200)

        # 计算冻结期影响系数
        freeze_factor = 1 + freeze_days / 100

        # 计算风险等级影响
        risk_factor_map = {'低': 0.9, '中': 1.0, '高': 1.1}
        risk_factor = risk_factor_map.get(risk_level, 1.0)

        # 应用修正系数
        delta_h = delta_h_base * freeze_factor * risk_factor * safety_factor * economy_factor

        # 根据需求类型确定区间宽度
        interval_map = {
            '基础型': 15,
            '标准型': 10,
            '强化型': 8
        }
        interval_width = interval_map.get(need_type, 10)

        # 计算推荐区间
        delta_h_range = (delta_h - interval_width, delta_h + interval_width)

        # 生成影响因素说明
        factors = f"""【ΔH影响因素贡献分析】
1. 应用场景 ({scene}): 基准焓值
   → 场景基准值: {delta_h_base} kJ/kg

2. 冻结期天数 ({freeze_days}天): 储能需求影响
   → 冻结期系数: {freeze_factor:.2f}
   → 调整后: {delta_h_base * freeze_factor:.2f} kJ/kg

3. 湿滑风险等级 ({risk_level}): 安全裕度影响
   → 风险系数: {risk_factor:.2f}
   → 调整后: {delta_h_base * freeze_factor * risk_factor:.2f} kJ/kg

4. 修正系数影响:
   → 安全修正系数: {safety_factor:.2f}
   → 经济修正系数: {economy_factor:.2f}
   → 综合修正: {(safety_factor * economy_factor):.2f}

基准值: {delta_h_base} kJ/kg
修正后推荐值: {delta_h:.2f} kJ/kg
推荐区间: {delta_h_range[0]:.2f} ~ {delta_h_range[1]:.2f} kJ/kg"""

        return delta_h, delta_h_range, factors

    def get_influence_factors(
        self,
        params: Dict,
        need_type: str,
        need_score: float
    ) -> Dict[str, float]:
        """
        获取各影响因子的贡献度

        返回:
            因子名称到贡献度的映射字典
        """
        # 提取参数
        risk_level = params.get('湿滑风险等级', '中')
        safety_priority = params.get('安全优先级', '中')
        economy_priority = params.get('经济性优先级', '中')
        freeze_days = params.get('冻结期天数', 60)
        snow_days = params.get('降雪天数', 20)
        scene = params.get('应用场景', '道路')
        min_temp = params.get('冬季极端最低气温', -15.0)
        avg_temp = params.get('冬季平均气温', -5.0)

        # 计算各项影响因子贡献度（归一化到0-100）
        factors = {
            '气候严酷度': self._normalize_factor(
                (abs(min_temp) + abs(avg_temp)) / 2,
                0, 30, reverse=False
            ),
            '冻结风险': self._normalize_factor(
                freeze_days / 100 + self.risk_scores.get(risk_level, 2) / 3,
                0, 2, reverse=False
            ),
            '降雪影响': self._normalize_factor(snow_days, 0, 60, reverse=False),
            '安全需求': self._normalize_factor(
                self.priority_scores.get(safety_priority, 2),
                1, 3, reverse=False
            ),
            '经济约束': self._normalize_factor(
                self.priority_scores.get(economy_priority, 2),
                1, 3, reverse=True
            ),
            '场景复杂度': self._normalize_factor(
                self.scene_delta_h.get(scene, 200),
                180, 220, reverse=False
            )
        }

        return factors

    def _normalize_factor(
        self,
        value: float,
        min_val: float,
        max_val: float,
        reverse: bool = False
    ) -> float:
        """
        归一化因子值到0-100范围

        参数:
            value: 原始值
            min_val: 最小值
            max_val: 最大值
            reverse: 是否反向（True则值越大分数越小）

        返回:
            归一化后的分数 (0-100)
        """
        if max_val == min_val:
            return 50

        normalized = (value - min_val) / (max_val - min_val) * 100

        if reverse:
            normalized = 100 - normalized

        return max(0, min(100, normalized))

    def generate_summary(
        self,
        need_type: str,
        need_score: float,
        tpc: float,
        tpc_range: Tuple[float, float],
        delta_h: float,
        delta_h_range: Tuple[float, float],
        region_name: str
    ) -> str:
        """
        生成推荐结论摘要

        参数:
            need_type: 需求类型
            need_score: 需求得分
            tpc: Tpc推荐值
            tpc_range: Tpc推荐区间
            delta_h: ΔH推荐值
            delta_h_range: ΔH推荐区间
            region_name: 地区名称

        返回:
            结论摘要文本
        """
        summary = f"""
═══════════════════════════════════════
      相变材料参数推荐结论摘要
═══════════════════════════════════════

【地区】{region_name}
【需求类型】{need_type}（综合得分：{need_score:.1f}分）

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

【目标相变温度 Tpc】
  推荐值：{tpc:.2f} ℃
  推荐区间：{tpc_range[0]:.2f} ~ {tpc_range[1]:.2f} ℃

【目标相变焓值 ΔH】
  推荐值：{delta_h:.2f} kJ/kg
  推荐区间：{delta_h_range[0]:.2f} ~ {delta_h_range[1]:.2f} kJ/kg

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

【推荐建议】
"""

        # 根据需求类型给出建议
        if need_type == '基础型':
            summary += """• 可选用常规相变材料，成本效益较好
• 建议重点考虑经济性因素
• 适用于一般防护场景"""
        elif need_type == '标准型':
            summary += """• 建议选用性能均衡的相变材料
• 兼顾安全性和经济性
• 适用于常规工程应用"""
        else:  # 强化型
            summary += """• 建议选用高性能相变材料
• 优先保证安全性和可靠性
• 适用于严苛环境和高安全要求场景"""

        summary += """

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

【方法说明】
本软件采用规则库+加权评分方法进行参数推荐。
当前版本为原型系统，采用规则模型进行辅助推荐。
后续可扩展为实验数据回归模型或机器学习模型。

═══════════════════════════════════════
        生成时间：{当前时间}
═══════════════════════════════════════
"""
        return summary
