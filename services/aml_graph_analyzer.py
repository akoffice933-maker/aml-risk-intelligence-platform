"""
AML Graph Analyzer - Графовый анализ транзакций

Модуль для создания графов транзакций с использованием networkx
и генерации PDF отчетов с использованием reportlab.
"""

import os
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import tempfile

logger = logging.getLogger(__name__)

# Проверка доступности networkx
try:
    import networkx as nx
    NETWORKX_AVAILABLE = True
except ImportError:
    NETWORKX_AVAILABLE = False
    logger.warning("networkx not available, graph analysis will be disabled")

# Проверка доступности reportlab
try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
    logger.warning("reportlab not available, PDF generation will be disabled")


class AMLGraphAnalyzer:
    """Класс для графового анализа транзакций и генерации PDF отчетов"""
    
    def __init__(self):
        """Инициализация анализатора"""
        if not NETWORKX_AVAILABLE:
            raise ImportError(
                "networkx not available. Install with: pip install networkx"
            )
        self.graph = None
    
    def build_transaction_graph(
        self,
        transactions: List[Dict],
        target_address: str
    ) -> nx.DiGraph:
        """
        Построение графа транзакций
        
        Args:
            transactions: Список транзакций
            target_address: Целевой адрес для анализа
            
        Returns:
            Направленный граф транзакций
        """
        if not NETWORKX_AVAILABLE:
            raise ImportError("networkx not available")
        
        G = nx.DiGraph()
        
        # Добавляем целевой адрес как центральный узел
        G.add_node(target_address, node_type='target', risk_score=0)
        
        # Обрабатываем транзакции
        for tx in transactions:
            from_addr = tx.get('from')
            to_addr = tx.get('to')
            amount = tx.get('amount', 0)
            token = tx.get('token', 'TRX')
            tx_id = tx.get('tx_id', 'unknown')
            timestamp = tx.get('timestamp', 0)
            
            if not from_addr or not to_addr:
                continue
            
            # Добавляем узлы
            if from_addr not in G:
                G.add_node(from_addr, node_type='source', risk_score=0)
            if to_addr not in G:
                G.add_node(to_addr, node_type='destination', risk_score=0)
            
            # Добавляем ребро (транзакцию)
            if G.has_edge(from_addr, to_addr):
                # Обновляем существующее ребро
                edge_data = G[from_addr][to_addr]
                edge_data['count'] = edge_data.get('count', 0) + 1
                edge_data['total_amount'] = edge_data.get('total_amount', 0) + amount
                edge_data['tx_ids'].append(tx_id)
            else:
                # Создаем новое ребро
                G.add_edge(
                    from_addr,
                    to_addr,
                    amount=amount,
                    count=1,
                    token=token,
                    tx_ids=[tx_id],
                    timestamp=timestamp
                )
        
        self.graph = G
        return G
    
    def analyze_graph(self, graph: Optional[nx.DiGraph] = None) -> Dict:
        """
        Анализ графа транзакций
        
        Args:
            graph: Граф для анализа (если None, используется self.graph)
            
        Returns:
            Результаты анализа графа
        """
        if not NETWORKX_AVAILABLE:
            raise ImportError("networkx not available")
        
        G = graph or self.graph
        if G is None:
            return {'error': 'No graph available'}
        
        # Базовая статистика
        num_nodes = G.number_of_nodes()
        num_edges = G.number_of_edges()
        
        # Степени узлов (количество связей)
        in_degrees = dict(G.in_degree())
        out_degrees = dict(G.out_degree())
        
        # Находим узлы с наибольшей степенью (наиболее активные)
        top_sources = sorted(
            in_degrees.items(),
            key=lambda x: x[1],
            reverse=True
        )[:10]
        
        top_destinations = sorted(
            out_degrees.items(),
            key=lambda x: x[1],
            reverse=True
        )[:10]
        
        # Вычисляем среднюю степень узлов
        avg_in_degree = sum(in_degrees.values()) / num_nodes if num_nodes > 0 else 0
        avg_out_degree = sum(out_degrees.values()) / num_nodes if num_nodes > 0 else 0
        
        # Объем транзакций по ребрам
        total_volume = sum(
            data.get('amount', 0) * data.get('count', 1)
            for _, _, data in G.edges(data=True)
        )
        
        # Проверка на циклы (может указывать на подозрительную активность)
        try:
            cycles = list(nx.simple_cycles(G))
            has_cycles = len(cycles) > 0
        except:
            cycles = []
            has_cycles = False
        
        # Связность графа
        if nx.is_strongly_connected(G):
            connectivity = 'strongly_connected'
        elif nx.is_weakly_connected(G):
            connectivity = 'weakly_connected'
        else:
            connectivity = 'disconnected'
        
        return {
            'num_nodes': num_nodes,
            'num_edges': num_edges,
            'total_volume': total_volume,
            'top_sources': top_sources,
            'top_destinations': top_destinations,
            'has_cycles': has_cycles,
            'num_cycles': len(cycles),
            'connectivity': connectivity,
            'graph_density': nx.density(G) if num_nodes > 1 else 0,
            'avg_in_degree': avg_in_degree,
            'avg_out_degree': avg_out_degree,
            'max_in_degree': max(in_degrees.values()) if in_degrees else 0,
            'max_out_degree': max(out_degrees.values()) if out_degrees else 0
        }
    
    def generate_pdf_report(
        self,
        address: str,
        analysis: Dict,
        graph_analysis: Dict,
        output_path: Optional[str] = None
    ) -> str:
        """
        Генерация PDF отчета
        
        Args:
            address: Анализируемый адрес
            analysis: Результаты AML анализа
            graph_analysis: Результаты графового анализа
            output_path: Путь для сохранения PDF (если None, создается временный файл)
            
        Returns:
            Путь к созданному PDF файлу
        """
        if not REPORTLAB_AVAILABLE:
            raise ImportError(
                "reportlab not available. Install with: pip install reportlab"
            )
        
        # Создаем временный файл, если путь не указан
        if output_path is None:
            temp_file = tempfile.NamedTemporaryFile(
                suffix='.pdf',
                delete=False,
                prefix='aml_report_'
            )
            output_path = temp_file.name
            temp_file.close()
        
        # Создаем PDF документ
        doc = SimpleDocTemplate(output_path, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()
        
        # Заголовок - создаем стиль локально БЕЗ добавления в stylesheet
        # Это предотвращает конфликты со стилями
        try:
            # Создаем стиль на основе Heading1, но не добавляем в stylesheet
            title_style = ParagraphStyle(
                'AMLReportTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#1a1a1a'),
                spaceAfter=30,
                alignment=TA_CENTER
            )
        except (KeyError, AttributeError):
            # Если не удалось создать, используем базовый стиль
            title_style = styles['Heading1']
        
        story.append(Paragraph("AML Risk Analysis Report", title_style))
        story.append(Spacer(1, 0.2*inch))
        
        # Информация об адресе
        story.append(Paragraph(f"<b>Address:</b> {address}", styles['Normal']))
        story.append(Paragraph(
            f"<b>Report Date:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            styles['Normal']
        ))
        story.append(Spacer(1, 0.3*inch))
        
        # Risk Score
        risk_score = analysis.get('risk_score', 0)
        risk_level = analysis.get('risk_level', 'UNKNOWN')
        risk_color = colors.red if risk_score >= 80 else (
            colors.orange if risk_score >= 60 else (
                colors.yellow if risk_score >= 40 else colors.green
            )
        )
        
        story.append(Paragraph(
            f"<b>Risk Score:</b> <font color='{risk_color.hexval()}'>{risk_score}/100</font>",
            styles['Heading2']
        ))
        story.append(Paragraph(f"<b>Risk Level:</b> {risk_level}", styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Графовый анализ
        story.append(Paragraph("Transaction Graph Analysis", styles['Heading2']))
        
        graph_data = [
            ['Metric', 'Value'],
            ['Total Nodes', str(graph_analysis.get('num_nodes', 0))],
            ['Total Edges', str(graph_analysis.get('num_edges', 0))],
            ['Total Volume', f"${graph_analysis.get('total_volume', 0):,.2f}"],
            ['Graph Density', f"{graph_analysis.get('graph_density', 0):.4f}"],
            ['Connectivity', graph_analysis.get('connectivity', 'unknown')],
            ['Has Cycles', 'Yes' if graph_analysis.get('has_cycles') else 'No'],
            ['Cycles Count', str(graph_analysis.get('num_cycles', 0))],
            ['Avg In-Degree', f"{graph_analysis.get('avg_in_degree', 0):.2f}"],
            ['Avg Out-Degree', f"{graph_analysis.get('avg_out_degree', 0):.2f}"],
        ]
        
        graph_table = Table(graph_data, colWidths=[3*inch, 2*inch])
        graph_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(graph_table)
        story.append(Spacer(1, 0.3*inch))
        
        # AML Analysis Details
        story.append(Paragraph("AML Analysis Details", styles['Heading2']))
        
        aml_data = [
            ['Metric', 'Value'],
            ['Transaction Count', str(analysis.get('transaction_count', 0))],
            ['Unique Sources', str(analysis.get('unique_sources', 0))],
            ['High Risk Sources', str(analysis.get('high_risk_sources', 0))],
        ]
        
        # Добавляем дополнительные метрики, если доступны
        if 'source_analysis' in analysis:
            source_analysis = analysis['source_analysis']
            if 'total_incoming' in source_analysis:
                aml_data.append(['Total Incoming', f"${source_analysis['total_incoming']:,.2f}"])
        
        aml_table = Table(aml_data, colWidths=[3*inch, 2*inch])
        aml_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(aml_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Детали расчета риска
        risk_factors = analysis.get('risk_factors', [])
        if risk_factors:
            story.append(Paragraph("Risk Factors Breakdown", styles['Heading2']))
            
            # Создаем таблицу с факторами риска
            factors_data = [['#', 'Risk Factor']]
            for idx, factor in enumerate(risk_factors[:10], 1):  # Первые 10 факторов
                # Обрезаем длинные факторы
                factor_text = factor[:80] + '...' if len(factor) > 80 else factor
                factors_data.append([str(idx), factor_text])
            
            factors_table = Table(factors_data, colWidths=[0.5*inch, 4.5*inch])
            factors_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ]))
            story.append(factors_table)
            story.append(Spacer(1, 0.3*inch))
        
        # Детали графового анализа (если есть топ источники)
        if 'top_sources' in graph_analysis and graph_analysis['top_sources']:
            story.append(Paragraph("Top Transaction Sources", styles['Heading2']))
            
            sources_data = [['Rank', 'Address', 'Connections']]
            for idx, (addr, degree) in enumerate(graph_analysis['top_sources'][:10], 1):
                # Обрезаем адрес для читаемости
                addr_short = f"{addr[:10]}...{addr[-6:]}" if len(addr) > 20 else addr
                sources_data.append([str(idx), addr_short, str(degree)])
            
            sources_table = Table(sources_data, colWidths=[0.8*inch, 3.2*inch, 1*inch])
            sources_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('ALIGN', (2, 0), (2, -1), 'CENTER'),  # Connections по центру
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ]))
            story.append(sources_table)
            story.append(Spacer(1, 0.3*inch))
        
        # Рекомендации на основе уровня риска
        story.append(Paragraph("Recommendations", styles['Heading2']))
        
        recommendations = []
        if risk_score >= 80:
            recommendations = [
                "🚨 IMMEDIATE ACTION REQUIRED",
                "• Block transaction immediately",
                "• Add address to internal blacklist",
                "• Notify compliance team",
                "• Consider law enforcement notification"
            ]
        elif risk_score >= 60:
            recommendations = [
                "⚠️ MANUAL REVIEW REQUIRED",
                "• Hold transaction for review",
                "• Request additional KYC documentation",
                "• Investigate funding sources",
                "• Monitor for 30 days"
            ]
        elif risk_score >= 40:
            recommendations = [
                "🔍 MONITOR CLOSELY",
                "• Flag for ongoing monitoring",
                "• Track subsequent transactions",
                "• Review in 7 days"
            ]
        else:
            recommendations = [
                "✅ LOW RISK",
                "• Transaction appears safe",
                "• Standard monitoring applies"
            ]
        
        for rec in recommendations:
            story.append(Paragraph(rec, styles['Normal']))
        
        story.append(Spacer(1, 0.2*inch))
        
        # Футер с информацией о системе - создаем стиль локально БЕЗ добавления в stylesheet
        try:
            footer_style = ParagraphStyle(
                'AMLReportFooter',
                parent=styles['Normal'],
                fontSize=8,
                textColor=colors.grey,
                alignment=TA_CENTER
            )
        except (KeyError, AttributeError):
            footer_style = styles['Normal']
        story.append(Spacer(1, 0.3*inch))
        story.append(Paragraph(
            f"Generated by AML Risk Intelligence Platform | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            footer_style
        ))
        
        # Строим PDF
        doc.build(story)
        
        return output_path


def check_analysis_modules_available() -> Tuple[bool, str]:
    """
    Проверка доступности модулей анализа
    
    Returns:
        (available: bool, message: str)
    """
    missing = []
    
    if not NETWORKX_AVAILABLE:
        missing.append("networkx")
    
    if not REPORTLAB_AVAILABLE:
        missing.append("reportlab (optional, for PDF)")
    
    if missing:
        return False, (
            "❌ AmlBot analysis modules not available.\n\n"
            "Required packages:\n"
            + "\n".join(f"• {pkg}" for pkg in missing) + "\n\n"
            "Install with: pip install networkx reportlab"
        )
    
    return True, ""
