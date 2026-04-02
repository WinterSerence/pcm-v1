# -*- coding: utf-8 -*-
"""
可视化模块
使用Plotly生成交互式图表
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np
from typing import Dict, Tuple, List


class Visualizer:
    """可视化组件类"""

    def __init__(self):
        """初始化可视化器"""
        # 设置中文字体和主题
        self.colors = {
            'primary': '#1f77b4',
            'secondary': '#ff7f0e',
            'success': '#2ca02c',
            'warning': '#d62728',
            'info': '#9467bd',
            'accent': '#8c564b'
        }

    def create_need_score_gauge(
        self,
        score: float,
        need_type: str
    ) -> go.Figure:
        """
        创建需求评分仪表盘

        参数:
            score: 需求得分 (0-100)
            need_type: 需求类型

        返回:
            Plotly图表对象
        """
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=score,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={
                'text': f"综合需求评分<br><span style='font-size:0.8em;color:gray'>{need_type}</span>",
                'font': {'size': 24}
            },
            delta={'reference': 50, 'increasing': {'color': "#d62728"}},
            gauge={
                'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "darkgray"},
                'bar': {'color': self._get_score_color(score)},
                'bgcolor': "white",
                'borderwidth': 2,
                'bordercolor': "gray",
                'steps': [
                    {'range': [0, 40], 'color': '#90EE90'},
                    {'range': [40, 70], 'color': '#FFD700'},
                    {'range': [70, 100], 'color': '#FFA07A'}
                ],
                'threshold': {
                    'line': {'color': "black", 'width': 4},
                    'thickness': 0.75,
                    'value': score
                }
            }
        ))

        fig.update_layout(
            height=350,
            margin=dict(l=20, r=20, t=60, b=20),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        return fig

    def create_tpc_delta_h_chart(
        self,
        tpc: float,
        tpc_range: Tuple[float, float],
        delta_h: float,
        delta_h_range: Tuple[float, float]
    ) -> go.Figure:
        """
        创建Tpc和ΔH推荐区间图

        参数:
            tpc: Tpc推荐值
            tpc_range: Tpc推荐区间
            delta_h: ΔH推荐值
            delta_h_range: ΔH推荐区间

        返回:
            Plotly图表对象
        """
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('目标相变温度 Tpc (℃)', '目标相变焓值 ΔH (kJ/kg)'),
            horizontal_spacing=0.3
        )

        # Tpc图表
        fig.add_trace(
            go.Scatter(
                x=[tpc_range[0], tpc, tpc_range[1]],
                y=[1, 1, 1],
                mode='lines+markers',
                name='Tpc区间',
                line=dict(color=self.colors['primary'], width=3),
                marker=dict(size=[8, 15, 8], color=self.colors['primary']),
                showlegend=False
            ),
            row=1, col=1
        )

        # Tpc区间填充
        fig.add_trace(
            go.Scatter(
                x=[tpc_range[0], tpc_range[0], tpc_range[1], tpc_range[1]],
                y=[0.9, 1.1, 1.1, 0.9],
                fill='toself',
                fillcolor='rgba(31, 119, 180, 0.2)',
                line=dict(color='rgba(255,255,255,0)'),
                showlegend=False,
                hoverinfo='skip'
            ),
            row=1, col=1
        )

        # ΔH图表
        fig.add_trace(
            go.Scatter(
                x=[delta_h_range[0], delta_h, delta_h_range[1]],
                y=[1, 1, 1],
                mode='lines+markers',
                name='ΔH区间',
                line=dict(color=self.colors['secondary'], width=3),
                marker=dict(size=[8, 15, 8], color=self.colors['secondary']),
                showlegend=False
            ),
            row=1, col=2
        )

        # ΔH区间填充
        fig.add_trace(
            go.Scatter(
                x=[delta_h_range[0], delta_h_range[0], delta_h_range[1], delta_h_range[1]],
                y=[0.9, 1.1, 1.1, 0.9],
                fill='toself',
                fillcolor='rgba(255, 127, 14, 0.2)',
                line=dict(color='rgba(255,255,255,0)'),
                showlegend=False,
                hoverinfo='skip'
            ),
            row=1, col=2
        )

        # 更新布局
        fig.update_xaxes(title_text="温度 (℃)", row=1, col=1)
        fig.update_xaxes(title_text="焓值 (kJ/kg)", row=1, col=2)
        fig.update_yaxes(showticklabels=False, range=[0.5, 1.5], row=1, col=1)
        fig.update_yaxes(showticklabels=False, range=[0.5, 1.5], row=1, col=2)

        fig.update_layout(
            height=300,
            margin=dict(l=20, r=20, t=60, b=60),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(248,248,248,0.8)"
        )

        return fig

    def create_influence_radar(
        self,
        factors: Dict[str, float]
    ) -> go.Figure:
        """
        创建影响因子雷达图

        参数:
            factors: 因子名称到贡献度的映射

        返回:
            Plotly图表对象
        """
        categories = list(factors.keys())
        values = list(factors.values())

        # 闭合雷达图
        categories_closed = categories + [categories[0]]
        values_closed = values + [values[0]]

        fig = go.Figure()

        fig.add_trace(go.Scatterpolar(
            r=values_closed,
            theta=categories_closed,
            fill='toself',
            name='影响因子',
            line_color=self.colors['info'],
            opacity=0.7,
            marker=dict(size=8)
        ))

        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100],
                    tickfont=dict(size=10)
                ),
                angularaxis=dict(
                    tickfont=dict(size=12)
                )
            ),
            showlegend=False,
            height=400,
            margin=dict(l=60, r=60, t=30, b=30),
            paper_bgcolor="rgba(0,0,0,0)"
        )

        return fig

    def create_influence_bar(
        self,
        factors: Dict[str, float]
    ) -> go.Figure:
        """
        创建影响因子条形图

        参数:
            factors: 因子名称到贡献度的映射

        返回:
            Plotly图表对象
        """
        categories = list(factors.keys())
        values = list(factors.values())

        # 排序
        sorted_data = sorted(zip(categories, values), key=lambda x: x[1], reverse=True)
        categories = [x[0] for x in sorted_data]
        values = [x[1] for x in sorted_data]

        fig = go.Figure()

        fig.add_trace(go.Bar(
            y=categories,
            x=values,
            orientation='h',
            marker=dict(
                color=values,
                colorscale='Viridis',
                showscale=True,
                colorbar=dict(title="贡献度", x=1.02)
            ),
            text=[f'{v:.1f}' for v in values],
            textposition='outside',
            textfont=dict(size=12)
        ))

        fig.update_layout(
            title="影响因子贡献度分析",
            xaxis_title="贡献度 (%)",
            yaxis_title="",
            height=400,
            margin=dict(l=120, r=120, t=60, b=40),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(248,248,248,0.8)",
            xaxis=dict(range=[0, 110])
        )

        return fig

    def create_comparison_chart(
        self,
        data_list: List[Dict],
        metric: str = 'tpc'
    ) -> go.Figure:
        """
        创建多地区对比图

        参数:
            data_list: 多个地区的数据列表
            metric: 对比指标 ('tpc' 或 'delta_h')

        返回:
            Plotly图表对象
        """
        if not data_list:
            return go.Figure()

        regions = [d.get('region_name', '未知') for d in data_list]

        if metric == 'tpc':
            values = [d.get('tpc', 0) for d in data_list]
            ranges = [d.get('tpc_range', (0, 0)) for d in data_list]
            title = "目标相变温度 Tpc 对比 (℃)"
            color = self.colors['primary']
        else:
            values = [d.get('delta_h', 0) for d in data_list]
            ranges = [d.get('delta_h_range', (0, 0)) for d in data_list]
            title = "目标相变焓值 ΔH 对比 (kJ/kg)"
            color = self.colors['secondary']

        fig = go.Figure()

        # 误差棒
        errors = [
            [abs(v - r[0]) for v, r in zip(values, ranges)],
            [abs(r[1] - v) for v, r in zip(values, ranges)]
        ]

        fig.add_trace(go.Bar(
            name=title,
            x=regions,
            y=values,
            error_y=dict(
                type='data',
                symmetric=False,
                array=errors[1],
                arrayminus=errors[0],
                color='rgba(0,0,0,0.5)'
            ),
            marker_color=color
        ))

        fig.update_layout(
            title=title,
            height=400,
            margin=dict(l=60, r=60, t=60, b=60),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(248,248,248,0.8)"
        )

        return fig

    def _get_score_color(self, score: float) -> str:
        """
        根据分数获取颜色

        参数:
            score: 分数 (0-100)

        返回:
            颜色代码
        """
        if score < 40:
            return '#2ca02c'  # 绿色
        elif score < 70:
            return '#FFD700'  # 金色
        else:
            return '#d62728'  # 红色
