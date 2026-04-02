# -*- coding: utf-8 -*-
"""
报告生成模块
使用reportlab生成PDF报告
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from datetime import datetime
from typing import Dict, Tuple
import os


class ReportGenerator:
    """PDF报告生成器"""

    def __init__(self):
        """初始化报告生成器"""
        self.page_width, self.page_height = A4
        self.register_fonts()

    def register_fonts(self):
        """注册中文字体"""
        try:
            # 尝试注册中文字体（如果系统中有的话）
            # Windows系统常用中文字体路径
            font_paths = [
                'C:/Windows/Fonts/simhei.ttf',  # 黑体
                'C:/Windows/Fonts/msyh.ttc',     # 微软雅黑
                'C:/Windows/Fonts/simsun.ttc',   # 宋体
            ]

            for font_path in font_paths:
                if os.path.exists(font_path):
                    try:
                        pdfmetrics.registerFont(TTFont('Chinese', font_path))
                        self.chinese_font = 'Chinese'
                        return
                    except:
                        continue

            # 如果没有找到中文字体，使用默认字体
            self.chinese_font = 'Helvetica'

        except Exception as e:
            # 发生异常时使用默认字体
            self.chinese_font = 'Helvetica'

    def create_styles(self) -> Dict:
        """创建样式字典"""
        styles = getSampleStyleSheet()

        # 标题样式
        styles.add(ParagraphStyle(
            name='ChineseTitle',
            fontName=self.chinese_font,
            fontSize=18,
            leading=24,
            alignment=1,  # 居中
            spaceAfter=30,
            textColor=colors.HexColor('#1a1a1a')
        ))

        # 一级标题
        styles.add(ParagraphStyle(
            name='ChineseHeading1',
            fontName=self.chinese_font,
            fontSize=14,
            leading=20,
            spaceBefore=20,
            spaceAfter=10,
            textColor=colors.HexColor('#2c3e50')
        ))

        # 二级标题
        styles.add(ParagraphStyle(
            name='ChineseHeading2',
            fontName=self.chinese_font,
            fontSize=12,
            leading=16,
            spaceBefore=15,
            spaceAfter=8,
            textColor=colors.HexColor('#34495e')
        ))

        # 正文样式
        styles.add(ParagraphStyle(
            name='ChineseBody',
            fontName=self.chinese_font,
            fontSize=10,
            leading=16,
            spaceBefore=6,
            spaceAfter=6,
            textColor=colors.HexColor('#2c3e50')
        ))

        # 强调样式
        styles.add(ParagraphStyle(
            name='ChineseHighlight',
            fontName=self.chinese_font,
            fontSize=11,
            leading=16,
            spaceBefore=6,
            spaceAfter=6,
            textColor=colors.HexColor('#e74c3c'),
            backColor=colors.HexColor('#ffeaa7')
        ))

        return styles

    def generate_report(
        self,
        params: Dict,
        need_type: str,
        need_score: float,
        tpc: float,
        tpc_range: Tuple[float, float],
        delta_h: float,
        delta_h_range: Tuple[float, float],
        factors_text: str,
        summary: str,
        output_path: str
    ) -> bool:
        """
        生成PDF报告

        参数:
            params: 输入参数
            need_type: 需求类型
            need_score: 需求得分
            tpc: Tpc推荐值
            tpc_range: Tpc推荐区间
            delta_h: ΔH推荐值
            delta_h_range: ΔH推荐区间
            factors_text: 影响因素说明
            summary: 结论摘要
            output_path: 输出文件路径

        返回:
            是否成功生成
        """
        try:
            doc = SimpleDocTemplate(
                output_path,
                pagesize=A4,
                rightMargin=2*cm,
                leftMargin=2*cm,
                topMargin=2*cm,
                bottomMargin=2*cm
            )

            styles = self.create_styles()
            story = []

            # 标题
            story.append(Paragraph(
                "相变材料参数推荐报告",
                styles['ChineseTitle']
            ))

            # 生成时间
            story.append(Paragraph(
                f"生成时间：{datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}",
                styles['ChineseBody']
            ))
            story.append(Spacer(1, 0.5*cm))

            # 一、输入参数
            story.append(Paragraph("一、输入参数", styles['ChineseHeading1']))
            story.append(Spacer(1, 0.3*cm))

            # 参数表格
            param_data = [
                ['参数名称', '参数值'],
                ['地区名称', params.get('地区名称', '未指定')],
                ['冬季极端最低气温', f"{params.get('冬季极端最低气温', 0)} ℃"],
                ['冬季平均气温', f"{params.get('冬季平均气温', 0)} ℃"],
                ['冻结期天数', f"{params.get('冻结期天数', 0)} 天"],
                ['降雪天数', f"{params.get('降雪天数', 0)} 天"],
                ['湿滑风险等级', params.get('湿滑风险等级', '中')],
                ['应用场景', params.get('应用场景', '道路')],
                ['安全优先级', params.get('安全优先级', '中')],
                ['经济性优先级', params.get('经济性优先级', '中')],
            ]

            param_table = Table(param_data, colWidths=[6*cm, 8*cm])
            param_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, -1), self.chinese_font),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ecf0f1')),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
            ]))

            story.append(param_table)
            story.append(Spacer(1, 0.5*cm))

            # 二、需求判别结果
            story.append(Paragraph("二、需求判别结果", styles['ChineseHeading1']))
            story.append(Spacer(1, 0.3*cm))

            need_data = [
                ['指标', '结果'],
                ['需求类型', need_type],
                ['综合得分', f"{need_score:.1f} 分"],
            ]

            need_table = Table(need_data, colWidths=[6*cm, 8*cm])
            need_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#9b59b6')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, -1), self.chinese_font),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ecf0f1')),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
            ]))

            story.append(need_table)
            story.append(Spacer(1, 0.5*cm))

            # 三、Tpc/ΔH推荐结果
            story.append(Paragraph("三、Tpc/ΔH推荐结果", styles['ChineseHeading1']))
            story.append(Spacer(1, 0.3*cm))

            result_data = [
                ['参数', '推荐值', '推荐区间'],
                ['目标相变温度 Tpc', f"{tpc:.2f} ℃", f"{tpc_range[0]:.2f} ~ {tpc_range[1]:.2f} ℃"],
                ['目标相变焓值 ΔH', f"{delta_h:.2f} kJ/kg", f"{delta_h_range[0]:.2f} ~ {delta_h_range[1]:.2f} kJ/kg"],
            ]

            result_table = Table(result_data, colWidths=[5*cm, 4.5*cm, 4.5*cm])
            result_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, -1), self.chinese_font),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ffeaa7')),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
            ]))

            story.append(result_table)
            story.append(Spacer(1, 0.5*cm))

            # 四、影响因素分析
            story.append(Paragraph("四、影响因素分析", styles['ChineseHeading1']))
            story.append(Spacer(1, 0.3*cm))

            # 简化的影响因素说明
            factors_lines = factors_text.split('\n')
            for line in factors_lines[:15]:  # 限制行数
                if line.strip():
                    story.append(Paragraph(line, styles['ChineseBody']))

            story.append(Spacer(1, 0.5*cm))

            # 五、方法说明
            story.append(Paragraph("五、方法说明", styles['ChineseHeading1']))
            story.append(Spacer(1, 0.3*cm))

            method_text = """
本软件采用规则库+加权评分方法进行相变材料参数推荐。

需求类型判别算法：
综合得分 = (风险等级分数 × 0.3) + (安全优先级分数 × 0.3)
          + (经济优先级反向分数 × 0.2) + (冻结期天数分数 × 0.2)

目标相变温度Tpc预测：
Tpc基准值 = 冬季平均气温 × 0.6 + 冬季极端最低气温 × 0.4
推荐区间根据需求类型动态调整

目标相变焓值ΔH预测：
ΔH基准值基于应用场景确定
综合考虑冻结期天数、风险等级和修正系数

当前版本为原型系统，采用规则模型进行辅助推荐。
后续可扩展为实验数据回归模型或机器学习模型。
            """

            for line in method_text.strip().split('\n'):
                if line.strip():
                    story.append(Paragraph(line.strip(), styles['ChineseBody']))

            story.append(Spacer(1, 0.5*cm))

            # 六、结论摘要
            story.append(Paragraph("六、结论摘要", styles['ChineseHeading1']))
            story.append(Spacer(1, 0.3*cm))

            # 提取摘要的关键信息
            summary_text = f"""
地区：{params.get('地区名称', '未指定')}
需求类型：{need_type}（综合得分：{need_score:.1f}分）

目标相变温度 Tpc：{tpc:.2f} ℃
推荐区间：{tpc_range[0]:.2f} ~ {tpc_range[1]:.2f} ℃

目标相变焓值 ΔH：{delta_h:.2f} kJ/kg
推荐区间：{delta_h_range[0]:.2f} ~ {delta_h_range[1]:.2f} kJ/kg
            """

            for line in summary_text.strip().split('\n'):
                if line.strip():
                    story.append(Paragraph(line.strip(), styles['ChineseBody']))

            story.append(Spacer(1, 1*cm))

            # 页脚
            story.append(Paragraph(
                "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
                styles['ChineseBody']
            ))
            story.append(Paragraph(
                "相变材料目标相变温度与相变焓值联合确定软件 V1.0",
                styles['ChineseBody']
            ))
            story.append(Paragraph(
                "本报告由软件自动生成，仅供参考",
                styles['ChineseBody']
            ))

            # 生成PDF
            doc.build(story)
            return True

        except Exception as e:
            print(f"生成PDF报告时出错: {str(e)}")
            return False
