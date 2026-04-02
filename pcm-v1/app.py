# -*- coding: utf-8 -*-
"""
相变材料目标相变温度与相变焓值联合确定软件 V1.0
主应用程序

功能说明：
- 地区数据输入
- 需求类型自动判别
- Tpc/ΔH 联合预测
- 参数修正
- 可视化结果
- PDF报告生成
"""

import streamlit as st
import pandas as pd
import numpy as np
import os
from datetime import datetime
import tempfile

# 导入核心模块
from core import PCMCalculator, Visualizer, ReportGenerator


# ==================== 页面配置 ====================
st.set_page_config(
    page_title="相变材料参数推荐系统",
    page_icon="🌡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS样式 - 正式科研/工程软件风格
st.markdown("""
<style>
    /* 顶部标题栏 */
    .header-bar {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        padding: 30px 20px;
        border-radius: 0 0 20px 20px;
        margin-bottom: 30px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }

    .header-title {
        color: white;
        font-size: 36px;
        font-weight: bold;
        text-align: center;
        margin: 0;
        padding: 0;
    }

    .header-subtitle {
        color: #e3f2fd;
        font-size: 16px;
        text-align: center;
        margin-top: 10px;
        font-weight: normal;
    }

    .header-info {
        color: #bbdefb;
        font-size: 13px;
        text-align: center;
        margin-top: 8px;
    }

    /* 主标题样式 */
    .section-title {
        font-size: 24px;
        font-weight: bold;
        color: #1e3c72;
        border-bottom: 3px solid #2a5298;
        padding-bottom: 10px;
        margin-top: 30px;
        margin-bottom: 20px;
    }

    /* 卡片样式 */
    .info-card {
        background-color: #ffffff;
        padding: 25px;
        border-radius: 10px;
        border-left: 5px solid #1e3c72;
        margin: 15px 0;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.08);
    }

    /* 结果卡片 */
    .result-card {
        background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%);
        padding: 25px;
        border-radius: 10px;
        border-left: 5px solid #1976d2;
        margin: 15px 0;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.08);
    }

    /* 强调卡片 */
    .highlight-card {
        background: linear-gradient(135deg, #fff3e0 0%, #ffe0b2 100%);
        padding: 25px;
        border-radius: 10px;
        border-left: 5px solid #ff9800;
        margin: 15px 0;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.08);
    }

    /* 成功卡片 */
    .success-card {
        background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%);
        padding: 25px;
        border-radius: 10px;
        border-left: 5px solid #4caf50;
        margin: 15px 0;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.08);
    }

    /* 警告卡片 */
    .warning-card {
        background: linear-gradient(135deg, #ffebee 0%, #ffcdd2 100%);
        padding: 25px;
        border-radius: 10px;
        border-left: 5px solid #f44336;
        margin: 15px 0;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.08);
    }

    /* 数据表格样式 */
    .data-table {
        font-size: 14px;
    }

    .data-table th {
        background-color: #1e3c72;
        color: white;
        font-weight: bold;
        padding: 12px;
        text-align: left;
    }

    .data-table td {
        padding: 10px 12px;
        border-bottom: 1px solid #e0e0e0;
    }

    .data-table tr:nth-child(even) {
        background-color: #f5f5f5;
    }

    .data-table tr:hover {
        background-color: #e3f2fd;
    }

    /* 分隔线 */
    .divider {
        height: 3px;
        background: linear-gradient(to right, #1e3c72, #2a5298);
        margin: 40px 0;
        border-radius: 2px;
    }

    /* 参数标签 */
    .param-label {
        font-weight: bold;
        color: #1e3c72;
        font-size: 14px;
    }

    /* 数值显示 */
    .value-display {
        font-size: 32px;
        font-weight: bold;
        color: #2a5298;
        text-align: center;
        margin: 10px 0;
    }

    /* 单位显示 */
    .unit-display {
        font-size: 16px;
        color: #666;
        text-align: center;
    }

    /* 页脚 */
    .footer {
        background-color: #f5f5f5;
        padding: 30px 20px;
        border-radius: 10px;
        margin-top: 50px;
        text-align: center;
        color: #666;
        border-top: 3px solid #1e3c72;
    }

    /* 按钮样式增强 */
    .stButton > button {
        background-color: #1e3c72;
        color: white;
        border-radius: 8px;
        font-weight: bold;
        padding: 12px 24px;
    }

    .stButton > button:hover {
        background-color: #2a5298;
    }

    /* 图表容器 */
    .chart-container {
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.08);
        margin: 15px 0;
    }
</style>
""", unsafe_allow_html=True)


# ==================== 初始化 ====================
@st.cache_resource
def init_components():
    """初始化组件"""
    calculator = PCMCalculator()
    visualizer = Visualizer()
    report_generator = ReportGenerator()
    return calculator, visualizer, report_generator


def load_sample_data():
    """加载示例数据"""
    data_path = os.path.join('data', 'sample_regions.csv')
    if os.path.exists(data_path):
        return pd.read_csv(data_path)
    return None


# 初始化组件
calculator, visualizer, report_generator = init_components()


# ==================== 主界面 ====================
def main():
    """主函数"""

    # 顶部标题栏
    st.markdown("""
    <div class="header-bar">
        <h1 class="header-title">相变材料目标相变温度与相变焓值联合确定软件</h1>
        <p class="header-subtitle">Phase Change Material Parameters Recommendation System V1.0</p>
        <p class="header-info">基于规则模型的工程辅助推荐系统 | 适用于道路、桥面、屋顶、广场等场景</p>
    </div>
    """, unsafe_allow_html=True)

    # 软件简介卡片
    st.markdown("""
    <div class="info-card">
        <h3 style="color: #1e3c72; margin-top: 0;">📌 软件简介</h3>
        <p style="font-size: 15px; line-height: 1.8;">
            本软件用于相变材料目标相变温度（Tpc）和相变焓值（ΔH）的智能推荐。通过输入地区气候数据、
            应用场景和优先级参数，系统自动判别需求类型，并基于规则库和加权评分算法给出Tpc和ΔH的
            推荐值及推荐区间，为相变储能材料的选型提供科学依据。
        </p>
        <table style="width: 100%; margin-top: 15px; border-collapse: collapse;">
            <tr>
                <td style="width: 50%; padding: 10px; vertical-align: top;">
                    <strong>核心功能：</strong>
                    <ul style="margin: 8px 0; padding-left: 20px;">
                        <li>地区数据多维度输入</li>
                        <li>需求类型自动判别</li>
                        <li>Tpc/ΔH 联合预测</li>
                        <li>参数实时修正</li>
                    </ul>
                </td>
                <td style="width: 50%; padding: 10px; vertical-align: top;">
                    <strong>输出内容：</strong>
                    <ul style="margin: 8px 0; padding-left: 20px;">
                        <li>需求类型及判别依据</li>
                        <li>Tpc/ΔH 推荐值及区间</li>
                        <li>影响因素贡献分析</li>
                        <li>PDF技术报告导出</li>
                    </ul>
                </td>
            </tr>
        </table>
        <p style="margin-top: 15px; padding: 10px; background-color: #e3f2fd; border-radius: 5px; font-size: 13px;">
            <strong>算法说明：</strong>当前版本采用规则模型进行辅助推荐，后续可扩展为实验数据回归模型或机器学习模型。
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    # ==================== 参数输入区 ====================
    st.markdown('<h2 class="section-title">📊 参数输入</h2>', unsafe_allow_html=True)

    # 加载示例数据
    sample_df = load_sample_data()

    # 示例数据选择
    if sample_df is not None and len(sample_df) > 0:
        use_sample = st.checkbox("使用示例数据快速填充", value=True)

        if use_sample:
            sample_region = st.selectbox(
                "选择示例地区",
                options=range(len(sample_df)),
                format_func=lambda x: sample_df.iloc[x]['地区名称']
            )

            # 自动填充示例数据
            sample_data = sample_df.iloc[sample_region]
            default_values = {
                '地区名称': str(sample_data['地区名称']),
                '冬季极端最低气温': float(sample_data['冬季极端最低气温']),
                '冬季平均气温': float(sample_data['冬季平均气温']),
                '冻结期天数': int(sample_data['冻结期天数']),
                '降雪天数': int(sample_data['降雪天数']),
                '湿滑风险等级': str(sample_data['湿滑风险等级']),
                '应用场景': str(sample_data['应用场景']),
                '安全优先级': str(sample_data['安全优先级']),
                '经济性优先级': str(sample_data['经济性优先级'])
            }
        else:
            default_values = {
                '地区名称': '自定义地区',
                '冬季极端最低气温': -15.0,
                '冬季平均气温': -5.0,
                '冻结期天数': 60,
                '降雪天数': 20,
                '湿滑风险等级': '中',
                '应用场景': '道路',
                '安全优先级': '中',
                '经济性优先级': '中'
            }
    else:
        default_values = {
            '地区名称': '自定义地区',
            '冬季极端最低气温': -15.0,
            '冬季平均气温': -5.0,
            '冻结期天数': 60,
            '降雪天数': 20,
            '湿滑风险等级': '中',
            '应用场景': '道路',
            '安全优先级': '中',
            '经济性优先级': '中'
        }

    # 创建输入表单
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 基本信息")
        region_name = st.text_input(
            "地区名称",
            value=default_values['地区名称'],
            help="输入待分析地区名称"
        )

        min_temp = st.number_input(
            "冬季极端最低气温 (℃)",
            value=default_values['冬季极端最低气温'],
            min_value=-50.0,
            max_value=0.0,
            step=0.5,
            help="该地区冬季历史极端最低气温"
        )

        avg_temp = st.number_input(
            "冬季平均气温 (℃)",
            value=default_values['冬季平均气温'],
            min_value=-30.0,
            max_value=10.0,
            step=0.5,
            help="该地区冬季平均气温"
        )

        freeze_days = st.number_input(
            "冻结期天数 (天)",
            value=default_values['冻结期天数'],
            min_value=0,
            max_value=180,
            step=1,
            help="年平均冻结期天数"
        )

        snow_days = st.number_input(
            "降雪天数 (天)",
            value=default_values['降雪天数'],
            min_value=0,
            max_value=100,
            step=1,
            help="年平均降雪天数"
        )

    with col2:
        st.markdown("#### 应用与优先级")
        risk_level = st.selectbox(
            "湿滑风险等级",
            options=['低', '中', '高'],
            index=['低', '中', '高'].index(default_values['湿滑风险等级']),
            help="该地区道路湿滑风险等级评估"
        )

        scene = st.selectbox(
            "应用场景",
            options=['道路', '桥面', '屋顶', '广场'],
            index=['道路', '桥面', '屋顶', '广场'].index(default_values['应用场景']),
            help="相变材料应用场景"
        )

        safety_priority = st.selectbox(
            "安全优先级",
            options=['低', '中', '高'],
            index=['低', '中', '高'].index(default_values['安全优先级']),
            help="工程安全要求优先级"
        )

        economy_priority = st.selectbox(
            "经济性优先级",
            options=['低', '中', '高'],
            index=['低', '中', '高'].index(default_values['经济性优先级']),
            help="经济成本控制优先级"
        )

    # 构建参数字典
    params = {
        '地区名称': region_name,
        '冬季极端最低气温': min_temp,
        '冬季平均气温': avg_temp,
        '冻结期天数': freeze_days,
        '降雪天数': snow_days,
        '湿滑风险等级': risk_level,
        '应用场景': scene,
        '安全优先级': safety_priority,
        '经济性优先级': economy_priority
    }

    # 参数预览表格
    with st.expander("📋 查看输入参数汇总"):
        param_df = pd.DataFrame({
            '参数类别': ['基本信息', '基本信息', '基本信息', '基本信息', '基本信息',
                       '风险评估', '应用场景', '优先级', '优先级'],
            '参数名称': ['地区名称', '冬季极端最低气温', '冬季平均气温', '冻结期天数', '降雪天数',
                       '湿滑风险等级', '应用场景', '安全优先级', '经济性优先级'],
            '参数值': [region_name, f'{min_temp} ℃', f'{avg_temp} ℃', f'{freeze_days} 天',
                     f'{snow_days} 天', risk_level, scene, safety_priority, economy_priority]
        })
        st.table(param_df)

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    # ==================== 计算与结果展示 ====================
    # 计算按钮
    if st.button("🔍 开始分析", type="primary", use_container_width=True):

        # 需求类型判别
        need_type, need_reasoning, need_score = calculator.calculate_need_type(params)

        # 参数修正区域
        st.markdown('<h2 class="section-title">🎚️ 参数修正</h2>', unsafe_allow_html=True)
        st.markdown("通过调整修正系数微调推荐结果：")

        col1, col2, col3 = st.columns(3)

        with col1:
            safety_factor = st.slider(
                "安全修正系数",
                min_value=0.8,
                max_value=1.2,
                value=1.0,
                step=0.05,
                help="增大系数提高安全裕度"
            )

        with col2:
            economy_factor = st.slider(
                "经济修正系数",
                min_value=0.8,
                max_value=1.2,
                value=1.0,
                step=0.05,
                help="增大系数提高经济性要求"
            )

        with col3:
            environment_factor = st.slider(
                "环境修正系数",
                min_value=0.8,
                max_value=1.2,
                value=1.0,
                step=0.05,
                help="增大系数适应严苛环境"
            )

        # 计算Tpc和ΔH
        tpc, tpc_range, tpc_factors = calculator.calculate_tpc(
            params, need_type, safety_factor, environment_factor
        )

        delta_h, delta_h_range, delta_h_factors = calculator.calculate_delta_h(
            params, need_type, safety_factor, economy_factor
        )

        # 获取影响因子
        influence_factors = calculator.get_influence_factors(params, need_type, need_score)

        # 生成摘要
        summary = calculator.generate_summary(
            need_type, need_score, tpc, tpc_range,
            delta_h, delta_h_range, region_name
        )

        # ==================== 结果展示 ====================
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

        # 需求判别结果
        st.markdown('<h2 class="section-title">📋 需求判别结果</h2>', unsafe_allow_html=True)

        st.markdown(f"""
        <div class="result-card">
            <table style="width: 100%;">
                <tr>
                    <td style="width: 50%; text-align: center; padding: 20px;">
                        <div style="font-size: 18px; color: #666; margin-bottom: 10px;">需求类型</div>
                        <div style="font-size: 36px; font-weight: bold; color: #1976d2;">{need_type}</div>
                    </td>
                    <td style="width: 50%; text-align: center; padding: 20px; border-left: 2px solid #90caf9;">
                        <div style="font-size: 18px; color: #666; margin-bottom: 10px;">综合得分</div>
                        <div style="font-size: 36px; font-weight: bold; color: #1976d2;">{need_score:.1f} <span style="font-size: 20px;">分</span></div>
                    </td>
                </tr>
            </table>
        </div>
        """, unsafe_allow_html=True)

        with st.expander("查看详细判别依据"):
            st.text(need_reasoning)

        # Tpc/ΔH推荐结果
        st.markdown('<h2 class="section-title">🎯 联合推荐结果</h2>', unsafe_allow_html=True)

        col1, col2 = st.columns(2)

        with col1:
            st.markdown(f"""
            <div class="success-card">
                <h3 style="color: #2e7d32; margin-top: 0; text-align: center;">目标相变温度 Tpc</h3>
                <div class="value-display">{tpc:.2f} ℃</div>
                <div style="text-align: center; margin: 15px 0;">
                    <span style="font-weight: bold; color: #666;">推荐区间：</span>
                    <span style="font-size: 18px; color: #2e7d32; font-weight: bold;">
                        {tpc_range[0]:.2f} ~ {tpc_range[1]:.2f} ℃
                    </span>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown(f"""
            <div class="success-card">
                <h3 style="color: #2e7d32; margin-top: 0; text-align: center;">目标相变焓值 ΔH</h3>
                <div class="value-display">{delta_h:.2f} kJ/kg</div>
                <div style="text-align: center; margin: 15px 0;">
                    <span style="font-weight: bold; color: #666;">推荐区间：</span>
                    <span style="font-size: 18px; color: #2e7d32; font-weight: bold;">
                        {delta_h_range[0]:.2f} ~ {delta_h_range[1]:.2f} kJ/kg
                    </span>
                </div>
            </div>
            """, unsafe_allow_html=True)

        # 影响因素说明
        with st.expander("查看Tpc影响因素分析"):
            st.text(tpc_factors)

        with st.expander("查看ΔH影响因素分析"):
            st.text(delta_h_factors)

        # ==================== 可视化分析 ====================
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        st.markdown('<h2 class="section-title">📊 可视化分析</h2>', unsafe_allow_html=True)

        # 仪表盘
        col1, col2 = st.columns([1, 1])

        with col1:
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            st.markdown("#### 综合需求评分")
            gauge_fig = visualizer.create_need_score_gauge(need_score, need_type)
            st.plotly_chart(gauge_fig, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

        with col2:
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            st.markdown("#### 影响因子雷达图")
            radar_fig = visualizer.create_influence_radar(influence_factors)
            st.plotly_chart(radar_fig, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

        # Tpc/ΔH区间图
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.markdown("#### Tpc / ΔH 推荐区间")
        range_fig = visualizer.create_tpc_delta_h_chart(tpc, tpc_range, delta_h, delta_h_range)
        st.plotly_chart(range_fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # 影响因子条形图
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.markdown("#### 影响因子贡献度")
        bar_fig = visualizer.create_influence_bar(influence_factors)
        st.plotly_chart(bar_fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # 结论摘要卡片
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        st.markdown('<h2 class="section-title">📝 结论摘要</h2>', unsafe_allow_html=True)

        st.markdown(f"""
        <div class="info-card">
            <table class="data-table" style="width: 100%; margin-bottom: 20px;">
                <tr>
                    <th colspan="2" style="text-align: center; font-size: 16px;">推荐参数汇总表</th>
                </tr>
                <tr>
                    <td style="width: 50%;"><strong>地区名称</strong></td>
                    <td>{region_name}</td>
                </tr>
                <tr>
                    <td><strong>需求类型</strong></td>
                    <td>{need_type}（{need_score:.1f}分）</td>
                </tr>
                <tr>
                    <td><strong>目标相变温度 Tpc</strong></td>
                    <td>{tpc:.2f} ℃（区间：{tpc_range[0]:.2f} ~ {tpc_range[1]:.2f} ℃）</td>
                </tr>
                <tr>
                    <td><strong>目标相变焓值 ΔH</strong></td>
                    <td>{delta_h:.2f} kJ/kg（区间：{delta_h_range[0]:.2f} ~ {delta_h_range[1]:.2f} kJ/kg）</td>
                </tr>
                <tr>
                    <td><strong>应用场景</strong></td>
                    <td>{scene}</td>
                </tr>
            </table>
        </div>
        """, unsafe_allow_html=True)

        # 详细摘要
        with st.expander("查看详细结论摘要"):
            st.text(summary)

        # ==================== 报告导出 ====================
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        st.markdown('<h2 class="section-title">📄 报告导出</h2>', unsafe_allow_html=True)

        st.markdown("""
        <div class="highlight-card">
            <h4 style="margin-top: 0; color: #ff9800;">PDF技术报告</h4>
            <p>点击下方按钮生成包含以下内容的PDF技术报告：</p>
            <ul style="line-height: 2;">
                <li>完整输入参数汇总</li>
                <li>需求判别结果与依据</li>
                <li>Tpc/ΔH推荐值及推荐区间</li>
                <li>影响因素详细分析</li>
                <li>算法方法说明</li>
                <li>结论摘要</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

        # 生成PDF报告
        if st.button("生成PDF报告", type="primary", key="generate_pdf"):
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                output_path = tmp_file.name

            success = report_generator.generate_report(
                params, need_type, need_score,
                tpc, tpc_range,
                delta_h, delta_h_range,
                tpc_factors,
                summary,
                output_path
            )

            if success:
                with open(output_path, 'rb') as f:
                    pdf_data = f.read()

                st.download_button(
                    label="📥 下载PDF报告",
                    data=pdf_data,
                    file_name=f"相变材料参数推荐报告_{region_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime='application/pdf'
                )

                # 清理临时文件
                try:
                    os.unlink(output_path)
                except:
                    pass
            else:
                st.error("PDF报告生成失败，请检查系统字体配置。")

    # ==================== 页脚 ====================
    st.markdown("""
    <div class="footer">
        <p style="font-size: 16px; font-weight: bold; color: #1e3c72; margin-bottom: 10px;">
            相变材料目标相变温度与相变焓值联合确定软件 V1.0
        </p>
        <p style="font-size: 14px;">
            本软件采用规则模型进行辅助推荐，结果仅供参考，不作为工程决策的唯一依据
        </p>
        <p style="font-size: 12px; color: #999; margin-top: 15px;">
            © 2024 软著展示原型 | 仅供学术研究和技术展示使用
        </p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
