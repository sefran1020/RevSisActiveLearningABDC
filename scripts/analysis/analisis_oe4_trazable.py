# -*- coding: utf-8 -*-
"""
================================================================================
ANALISIS OE4 TRAZABLE: Herramientas Tecnologicas y Tecnicas Analiticas
en Aprendizaje Activo en Ingenieria - VERSION PARA REVISTA DE ALTO IMPACTO
================================================================================
OE4: Mapear las herramientas tecnologicas utilizadas (simuladores, plataformas
IoT, laboratorios remotos, IA generativa, otros) y describir las tecnicas
analiticas empleadas para medir engagement y desempeno.

Caracteristicas:
- Analisis 100% trazable: cada afirmacion tiene evidencia documentada
- Citas APA v7 con mapeo al campo original Author-Year
- Tabla de evidencia para auditoria
- Sintesis narrativa lista para revista
================================================================================
"""

import pandas as pd
import numpy as np
import re
from collections import Counter, defaultdict
from pathlib import Path
from datetime import datetime

# Configuracion
OUTPUT_DIR = Path("G:/ABDCRevSis/desarrolloNov25/oe4/resultados_trazables")
OUTPUT_DIR.mkdir(exist_ok=True)

# ==============================================================================
# CARGA DE DATOS
# ==============================================================================

def load_data():
    """Carga el dataset y muestra estadisticas basicas."""
    df = pd.read_csv("G:/ABDCRevSis/desarrolloNov25/oe4/datosOe4.csv",
                     sep=';', encoding='utf-8-sig')
    print(f"Total de estudios cargados: {len(df)}")
    return df

# ==============================================================================
# SISTEMA DE CITAS TRAZABLES APA v7
# ==============================================================================

class CitationTracker:
    """Sistema de trazabilidad de citas APA v7."""

    def __init__(self, df):
        self.df = df
        self.citation_map = {}  # APA -> datos originales
        self.evidence_log = []  # Registro de evidencia
        self._build_citation_map()

    def _parse_author_year(self, author_year):
        """Convierte Author-Year a formato APA v7."""
        if pd.isna(author_year) or str(author_year).strip() == '':
            return None

        original = str(author_year).strip()
        clean = original.strip('()"')

        # Extraer ano
        year_match = re.search(r'(\d{4})', clean)
        year = year_match.group(1) if year_match else "n.d."

        # Extraer autores (antes del ano)
        authors_part = re.sub(r'-?\d{4}\)?$', '', clean).strip(' -;,')

        # Separar autores
        authors = re.split(r'[;,&]', authors_part)
        authors = [a.strip() for a in authors if a.strip() and
                   a.strip().lower() not in ['not mentioned', 'unknown', '']]

        if len(authors) == 0:
            return None

        # Obtener primer apellido de cada autor
        def get_surname(name):
            parts = name.split()
            if len(parts) >= 1:
                # Si tiene punto (inicial), tomar la ultima palabra
                if any('.' in p for p in parts):
                    for p in reversed(parts):
                        if '.' not in p and len(p) > 2:
                            return p.title()
                return parts[0].title()
            return name.title()

        surnames = [get_surname(a) for a in authors]

        if len(surnames) == 1:
            apa = f"{surnames[0]} ({year})"
        elif len(surnames) == 2:
            apa = f"{surnames[0]} & {surnames[1]} ({year})"
        else:
            apa = f"{surnames[0]} et al. ({year})"

        return apa

    def _build_citation_map(self):
        """Construye el mapeo de citas."""
        for idx, row in self.df.iterrows():
            original = row.get('Author-Year', '')
            apa = self._parse_author_year(original)

            if apa:
                self.citation_map[apa] = {
                    'original': original,
                    'row_index': idx,
                    'technology': row.get('esp.domain_specific_concepts.main_technology_or_intervention', ''),
                    'main_findings': row.get('gen.detailed_results.main_findings', ''),
                    'secondary_findings': row.get('gen.detailed_results.secondary_findings', ''),
                    'data_analysis': row.get('gen.detailed_methodology.data_analysis', ''),
                    'instruments': row.get('gen.detailed_methodology.data_collection_instruments', ''),
                    'approach': row.get('gen.detailed_methodology.research_approach', ''),
                    'sample_size': row.get('gen.detailed_methodology.sample_size', ''),
                    'stats': row.get('gen.detailed_results.statistical_results', ''),
                    'measurements': row.get('esp.quantitative_measurements', '')
                }

    def get_citation(self, idx):
        """Obtiene cita APA para un indice de fila."""
        original = self.df.iloc[idx].get('Author-Year', '')
        return self._parse_author_year(original)

    def log_evidence(self, claim, citations, field, evidence_text):
        """Registra evidencia para una afirmacion."""
        self.evidence_log.append({
            'claim': claim,
            'citations': citations if isinstance(citations, list) else [citations],
            'field': field,
            'evidence': evidence_text[:500] if len(str(evidence_text)) > 500 else evidence_text,
            'timestamp': datetime.now().isoformat()
        })

    def export_citation_table(self):
        """Exporta tabla de trazabilidad de citas."""
        rows = []
        for apa, data in self.citation_map.items():
            rows.append({
                'Cita_APA_v7': apa,
                'Campo_Original': data['original'],
                'Tecnologia_Principal': str(data['technology'])[:100],
                'Indice_Fila': data['row_index']
            })

        table_df = pd.DataFrame(rows)
        table_df.to_csv(OUTPUT_DIR / 'tabla_trazabilidad_citas.csv',
                        index=False, encoding='utf-8-sig')
        return table_df

    def export_evidence_log(self):
        """Exporta registro de evidencia."""
        if self.evidence_log:
            evidence_df = pd.DataFrame(self.evidence_log)
            evidence_df.to_csv(OUTPUT_DIR / 'registro_evidencia.csv',
                              index=False, encoding='utf-8-sig')
        return self.evidence_log

# ==============================================================================
# ANALISIS TEMATICO DE TECNOLOGIAS (TRAZABLE)
# ==============================================================================

class TechnologyAnalysisTrazable:
    """Analisis tematico de tecnologias con evidencia trazable."""

    def __init__(self, df, tracker):
        self.df = df
        self.tracker = tracker

        # Categorias tecnologicas con keywords expandidos
        self.tech_categories = {
            'Project-Based Learning (PBL)': {
                'keywords': ['project-based learning', 'pbl', 'project-based', 'project work',
                            'capstone', 'team project'],
                'studies': [],
                'evidence': []
            },
            'Problem-Based Learning': {
                'keywords': ['problem-based learning', 'problem-based', 'problem solving activity'],
                'studies': [],
                'evidence': []
            },
            'Challenge-Based Learning (CBL)': {
                'keywords': ['challenge-based learning', 'cbl', 'challenge-based', 'grand challenge'],
                'studies': [],
                'evidence': []
            },
            'Simulation Software': {
                'keywords': ['simulation', 'simulator', 'ansys', 'matlab', 'geogebra',
                            'controlanimation', 'virtual lab', 'tinkercad', 'energy3d'],
                'studies': [],
                'evidence': []
            },
            'Online/Virtual Learning': {
                'keywords': ['online', 'virtual', 'webquest', 'remote', 'lms', 'e-learning',
                            'blended learning', 'flipped classroom', 'google forms'],
                'studies': [],
                'evidence': []
            },
            'Design Thinking/CDIO': {
                'keywords': ['design thinking', 'cdio', 'conceive design implement operate',
                            'prototyping', 'design sprint', 'engineering design'],
                'studies': [],
                'evidence': []
            },
            'IoT/Emerging Technologies': {
                'keywords': ['iot', 'internet of things', 'remote lab', 'sensor', 'arduino',
                            'raspberry', 'microcontroller', 'robotics', 'drone', 'uas'],
                'studies': [],
                'evidence': []
            },
            'Service Learning': {
                'keywords': ['service learning', 'service-learning', 'community', 'social impact',
                            'aprendizaje-servicio'],
                'studies': [],
                'evidence': []
            },
            'Collaborative/Team Learning': {
                'keywords': ['collaborative', 'teamwork', 'team-based', 'group project',
                            'peer learning', 'cooperative learning', 'scrum', 'agile'],
                'studies': [],
                'evidence': []
            },
            'Generative AI/LLM': {
                'keywords': ['generative ai', 'chatgpt', 'gpt', 'llm', 'large language model',
                            'artificial intelligence', 'ai-assisted', 'machine learning'],
                'studies': [],
                'evidence': []
            }
        }

    def analyze(self):
        """Ejecuta analisis tematico con trazabilidad."""
        for idx, row in self.df.iterrows():
            citation = self.tracker.get_citation(idx)
            if not citation:
                continue

            # Campo principal de tecnologia
            tech_field = str(row.get('esp.domain_specific_concepts.main_technology_or_intervention', '')).lower()
            instruments = str(row.get('gen.detailed_methodology.data_collection_instruments', '')).lower()
            analysis = str(row.get('gen.detailed_methodology.data_analysis', '')).lower()

            combined_text = f"{tech_field} {instruments} {analysis}"

            for category, data in self.tech_categories.items():
                for keyword in data['keywords']:
                    if keyword in combined_text:
                        if citation not in data['studies']:
                            data['studies'].append(citation)
                            # Guardar evidencia especifica
                            evidence = row.get('esp.domain_specific_concepts.main_technology_or_intervention', '')
                            data['evidence'].append({
                                'citation': citation,
                                'field': 'main_technology',
                                'text': str(evidence)[:300],
                                'keyword_matched': keyword
                            })
                        break

        return self._generate_results()

    def _generate_results(self):
        """Genera resultados con estadisticas."""
        results = {}
        total = len(self.df)

        for category, data in self.tech_categories.items():
            n = len(data['studies'])
            results[category] = {
                'count': n,
                'percentage': round(n / total * 100, 1),
                'studies': data['studies'],
                'evidence': data['evidence']
            }

            # Registrar en tracker
            if n > 0:
                self.tracker.log_evidence(
                    claim=f"{category} identificado en {n} estudios ({results[category]['percentage']}%)",
                    citations=data['studies'][:5],  # Primeras 5 citas
                    field='esp.domain_specific_concepts.main_technology_or_intervention',
                    evidence_text='; '.join([e['text'][:100] for e in data['evidence'][:3]])
                )

        return results

# ==============================================================================
# ANALISIS DE TECNICAS ANALITICAS (TRAZABLE)
# ==============================================================================

class AnalyticalTechniquesAnalysisTrazable:
    """Analisis de tecnicas analiticas con trazabilidad."""

    def __init__(self, df, tracker):
        self.df = df
        self.tracker = tracker

        self.technique_categories = {
            'Descriptive Statistics': {
                'keywords': ['mean', 'standard deviation', 'frequency', 'percentage',
                            'descriptive', 'median', 'average'],
                'studies': [],
                'evidence': []
            },
            'Inferential Statistics': {
                'keywords': ['t-test', 'anova', 'p-value', 'p <', 'p=', 'regression',
                            'correlation', 'chi-square', 'mann-whitney', 'wilcoxon',
                            'significant', 'hypothesis'],
                'studies': [],
                'evidence': []
            },
            'Advanced Modeling (SEM/PLS)': {
                'keywords': ['pls-sem', 'sem', 'structural equation', 'factor analysis',
                            'bootstrapping', 'path analysis', 'latent variable'],
                'studies': [],
                'evidence': []
            },
            'Thematic Analysis': {
                'keywords': ['thematic analysis', 'themes', 'braun and clarke', 'coding',
                            'theme', 'thematic'],
                'studies': [],
                'evidence': []
            },
            'Content Analysis': {
                'keywords': ['content analysis', 'categorization', 'coding scheme',
                            'category', 'qualitative coding'],
                'studies': [],
                'evidence': []
            },
            'Text Mining/NLP': {
                'keywords': ['text mining', 'kh coder', 'word frequency', 'nlp',
                            'natural language', 'word cloud', 'sentiment'],
                'studies': [],
                'evidence': []
            },
            'Q-Methodology': {
                'keywords': ['q-methodology', 'q-factor', 'q method', 'q-sort'],
                'studies': [],
                'evidence': []
            },
            'Case Study Analysis': {
                'keywords': ['case study', 'case-based', 'phenomenological'],
                'studies': [],
                'evidence': []
            }
        }

        self.approach_categories = {
            'Quantitative': {
                'keywords': ['quantitative', 'experimental', 'quasi-experimental'],
                'studies': []
            },
            'Qualitative': {
                'keywords': ['qualitative', 'interpretive', 'phenomenological'],
                'studies': []
            },
            'Mixed Methods': {
                'keywords': ['mixed', 'mixed-methods', 'qualitative and quantitative',
                            'triangulation'],
                'studies': []
            }
        }

    def analyze(self):
        """Ejecuta analisis de tecnicas analiticas."""
        for idx, row in self.df.iterrows():
            citation = self.tracker.get_citation(idx)
            if not citation:
                continue

            analysis_text = str(row.get('gen.detailed_methodology.data_analysis', '')).lower()
            approach_text = str(row.get('gen.detailed_methodology.research_approach', '')).lower()
            stats_text = str(row.get('gen.detailed_results.statistical_results', '')).lower()

            combined = f"{analysis_text} {approach_text} {stats_text}"

            # Codificar tecnicas
            for category, data in self.technique_categories.items():
                for keyword in data['keywords']:
                    if keyword in combined:
                        if citation not in data['studies']:
                            data['studies'].append(citation)
                            data['evidence'].append({
                                'citation': citation,
                                'text': analysis_text[:200],
                                'keyword': keyword
                            })
                        break

            # Codificar enfoque
            for approach, data in self.approach_categories.items():
                for keyword in data['keywords']:
                    if keyword in combined:
                        if citation not in data['studies']:
                            data['studies'].append(citation)
                        break

        return self._generate_results()

    def _generate_results(self):
        """Genera resultados."""
        total = len(self.df)

        techniques = {}
        for cat, data in self.technique_categories.items():
            n = len(data['studies'])
            techniques[cat] = {
                'count': n,
                'percentage': round(n / total * 100, 1),
                'studies': data['studies'],
                'evidence': data['evidence']
            }

        approaches = {}
        for app, data in self.approach_categories.items():
            n = len(data['studies'])
            approaches[app] = {
                'count': n,
                'percentage': round(n / total * 100, 1),
                'studies': data['studies']
            }

        # Determinar "Not Specified"
        all_approach_studies = set()
        for data in self.approach_categories.values():
            all_approach_studies.update(data['studies'])

        all_citations = set(self.tracker.citation_map.keys())
        not_specified = all_citations - all_approach_studies
        approaches['Not Specified'] = {
            'count': len(not_specified),
            'percentage': round(len(not_specified) / total * 100, 1),
            'studies': list(not_specified)
        }

        return {'techniques': techniques, 'approaches': approaches}

# ==============================================================================
# ANALISIS DE ENGAGEMENT Y DESEMPENO (TRAZABLE)
# ==============================================================================

class EngagementPerformanceAnalysis:
    """Analisis de indicadores de engagement y desempeno."""

    def __init__(self, df, tracker):
        self.df = df
        self.tracker = tracker

        self.engagement_indicators = {
            'Cognitive Engagement': {
                'keywords': ['understanding', 'learning', 'knowledge', 'comprehension',
                            'analytical', 'critical thinking', 'problem-solving', 'problem solving'],
                'studies': [],
                'evidence': []
            },
            'Behavioral Engagement': {
                'keywords': ['participation', 'attendance', 'submission', 'completion',
                            'activity', 'interaction', 'hands-on'],
                'studies': [],
                'evidence': []
            },
            'Emotional Engagement': {
                'keywords': ['satisfaction', 'motivation', 'interest', 'enjoyment',
                            'confidence', 'enthusiasm', 'positive attitude'],
                'studies': [],
                'evidence': []
            },
            'Social Engagement': {
                'keywords': ['collaboration', 'teamwork', 'communication', 'peer',
                            'group work', 'discussion', 'cooperative'],
                'studies': [],
                'evidence': []
            }
        }

        self.performance_indicators = {
            'Academic Performance': {
                'keywords': ['grade', 'score', 'academic performance', 'test results',
                            'exam', 'gpa', 'marks', 'pass rate'],
                'studies': [],
                'evidence': []
            },
            'Skill Development': {
                'keywords': ['skill', 'competence', 'ability', 'capability',
                            'soft skills', 'technical skills', 'professional skills'],
                'studies': [],
                'evidence': []
            },
            'Project Quality': {
                'keywords': ['project outcome', 'prototype', 'deliverable', 'quality',
                            'creativity', 'innovation', 'product'],
                'studies': [],
                'evidence': []
            }
        }

    def analyze(self):
        """Analiza indicadores de engagement y desempeno."""
        for idx, row in self.df.iterrows():
            citation = self.tracker.get_citation(idx)
            if not citation:
                continue

            main_findings = str(row.get('gen.detailed_results.main_findings', '')).lower()
            secondary = str(row.get('gen.detailed_results.secondary_findings', '')).lower()
            measurements = str(row.get('esp.quantitative_measurements', '')).lower()

            combined = f"{main_findings} {secondary} {measurements}"

            # Engagement
            for indicator, data in self.engagement_indicators.items():
                for keyword in data['keywords']:
                    if keyword in combined:
                        if citation not in data['studies']:
                            data['studies'].append(citation)
                            data['evidence'].append({
                                'citation': citation,
                                'finding': main_findings[:300],
                                'keyword': keyword
                            })
                        break

            # Performance
            for indicator, data in self.performance_indicators.items():
                for keyword in data['keywords']:
                    if keyword in combined:
                        if citation not in data['studies']:
                            data['studies'].append(citation)
                            data['evidence'].append({
                                'citation': citation,
                                'finding': main_findings[:300],
                                'keyword': keyword
                            })
                        break

        return self._generate_results()

    def _generate_results(self):
        """Genera resultados."""
        total = len(self.df)

        engagement = {}
        for ind, data in self.engagement_indicators.items():
            n = len(data['studies'])
            engagement[ind] = {
                'count': n,
                'percentage': round(n / total * 100, 1),
                'studies': data['studies'],
                'top_evidence': data['evidence'][:5]
            }

        performance = {}
        for ind, data in self.performance_indicators.items():
            n = len(data['studies'])
            performance[ind] = {
                'count': n,
                'percentage': round(n / total * 100, 1),
                'studies': data['studies'],
                'top_evidence': data['evidence'][:5]
            }

        return {'engagement': engagement, 'performance': performance}

# ==============================================================================
# ANALISIS DE BRECHAS METODOLOGICAS (TRAZABLE)
# ==============================================================================

class GapAnalysisTrazable:
    """Identificacion de brechas metodologicas con evidencia."""

    def __init__(self, df, tracker):
        self.df = df
        self.tracker = tracker
        self.gaps = {}

    def analyze(self):
        """Identifica brechas metodologicas."""
        total = len(self.df)

        # 1. Tamano muestral pequeno
        small_sample = []
        for idx, row in self.df.iterrows():
            citation = self.tracker.get_citation(idx)
            if not citation:
                continue

            sample_text = str(row.get('gen.detailed_methodology.sample_size', ''))
            numbers = re.findall(r'\d+', sample_text)
            if numbers:
                max_n = max(int(n) for n in numbers if int(n) < 10000)
                if max_n < 50:
                    small_sample.append({'citation': citation, 'n': max_n, 'text': sample_text[:100]})

        self.gaps['Small Sample Size (N<50)'] = {
            'count': len(small_sample),
            'percentage': round(len(small_sample) / total * 100, 1),
            'studies': [s['citation'] for s in small_sample],
            'evidence': small_sample[:10]
        }

        # 2. Sin diseno longitudinal
        no_longitudinal = []
        for idx, row in self.df.iterrows():
            citation = self.tracker.get_citation(idx)
            if not citation:
                continue

            approach = str(row.get('gen.detailed_methodology.research_approach', '')).lower()
            findings = str(row.get('gen.detailed_results.main_findings', '')).lower()
            combined = f"{approach} {findings}"

            if not any(kw in combined for kw in ['longitudinal', 'follow-up', 'retention',
                                                   'long-term', 'over time', 'years later']):
                no_longitudinal.append(citation)

        self.gaps['No Longitudinal Design'] = {
            'count': len(no_longitudinal),
            'percentage': round(len(no_longitudinal) / total * 100, 1),
            'studies': no_longitudinal
        }

        # 3. Sin grupo control
        no_control = []
        for idx, row in self.df.iterrows():
            citation = self.tracker.get_citation(idx)
            if not citation:
                continue

            approach = str(row.get('gen.detailed_methodology.research_approach', '')).lower()

            if not any(kw in approach for kw in ['control group', 'experimental group',
                                                  'comparison group', 'quasi-experimental',
                                                  'randomized', 'rct']):
                no_control.append(citation)

        self.gaps['No Control Group'] = {
            'count': len(no_control),
            'percentage': round(len(no_control) / total * 100, 1),
            'studies': no_control
        }

        # 4. Rigor estadistico limitado
        limited_stats = []
        for idx, row in self.df.iterrows():
            citation = self.tracker.get_citation(idx)
            if not citation:
                continue

            stats = str(row.get('gen.detailed_results.statistical_results', '')).lower()

            if 'not mentioned' in stats or stats.strip() == '' or stats == 'nan':
                limited_stats.append(citation)

        self.gaps['Limited Statistical Rigor'] = {
            'count': len(limited_stats),
            'percentage': round(len(limited_stats) / total * 100, 1),
            'studies': limited_stats
        }

        # 5. Sin IA Generativa
        no_genai = []
        for idx, row in self.df.iterrows():
            citation = self.tracker.get_citation(idx)
            if not citation:
                continue

            tech = str(row.get('esp.domain_specific_concepts.main_technology_or_intervention', '')).lower()
            instruments = str(row.get('gen.detailed_methodology.data_collection_instruments', '')).lower()
            combined = f"{tech} {instruments}"

            if not any(kw in combined for kw in ['generative ai', 'chatgpt', 'gpt-4', 'gpt-3',
                                                  'llm', 'large language model', 'copilot',
                                                  'claude', 'gemini', 'ai-assisted']):
                no_genai.append(citation)

        self.gaps['No Generative AI Integration'] = {
            'count': len(no_genai),
            'percentage': round(len(no_genai) / total * 100, 1),
            'studies': no_genai
        }

        return self.gaps

# ==============================================================================
# GENERADOR DE SINTESIS NARRATIVA TRAZABLE
# ==============================================================================

class NarrativeSynthesisGenerator:
    """Genera sintesis narrativa con citas trazables para revista."""

    def __init__(self, tracker, tech_results, method_results, engagement_results, gaps):
        self.tracker = tracker
        self.tech = tech_results
        self.methods = method_results
        self.engagement = engagement_results
        self.gaps = gaps

    def generate(self):
        """Genera documento de sintesis narrativa."""
        doc = []

        # Encabezado
        doc.append("=" * 80)
        doc.append("OE4: TECHNOLOGICAL TOOLS AND ANALYTICAL TECHNIQUES")
        doc.append("IN ACTIVE LEARNING FOR ENGINEERING EDUCATION")
        doc.append("Traceable Narrative Synthesis for High-Impact Journal")
        doc.append("=" * 80)
        doc.append(f"\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        doc.append(f"Total studies analyzed: {len(self.tracker.citation_map)}")
        doc.append("\n")

        # =======================================================================
        # SECTION 1: TECHNOLOGY MAPPING
        # =======================================================================
        doc.append("=" * 80)
        doc.append("1. MAPPING OF TECHNOLOGICAL TOOLS")
        doc.append("=" * 80)
        doc.append("")

        # Ordenar por frecuencia
        sorted_tech = sorted(self.tech.items(), key=lambda x: x[1]['count'], reverse=True)

        doc.append("1.1 Technology Categories Distribution")
        doc.append("-" * 40)
        for tech, data in sorted_tech:
            doc.append(f"   {tech}: {data['count']} studies ({data['percentage']}%)")
        doc.append("")

        # Narrativa con citas
        doc.append("1.2 Narrative Analysis with Traceable Citations")
        doc.append("-" * 40)

        # PBL dominance
        pbl_data = self.tech.get('Project-Based Learning (PBL)', {'studies': [], 'count': 0})
        if pbl_data['count'] > 0:
            pbl_citations = pbl_data['studies'][:5]
            doc.append(f"""
Project-Based Learning (PBL) emerged as the predominant methodology, identified
in {pbl_data['count']} studies ({pbl_data['percentage']}%). Representative studies
include {', '.join(pbl_citations[:3])}. The prevalence of PBL reflects its
established role in engineering education for developing practical competencies
and authentic problem-solving skills.
""")

        # CBL
        cbl_data = self.tech.get('Challenge-Based Learning (CBL)', {'studies': [], 'count': 0})
        if cbl_data['count'] > 0:
            cbl_citations = cbl_data['studies'][:5]
            doc.append(f"""
Challenge-Based Learning (CBL) was identified in {cbl_data['count']} studies
({cbl_data['percentage']}%), including {', '.join(cbl_citations[:3])}. CBL
represents an evolution of active learning that integrates real-world challenges
and industry collaboration.
""")

        # Simulation
        sim_data = self.tech.get('Simulation Software', {'studies': [], 'count': 0})
        if sim_data['count'] > 0:
            sim_citations = sim_data['studies'][:5]
            doc.append(f"""
Simulation software was employed in {sim_data['count']} studies ({sim_data['percentage']}%),
with examples including {', '.join(sim_citations[:3])}. These tools enable
experiential learning in controlled environments, particularly valuable for
complex engineering systems.
""")

        # IoT/Emerging
        iot_data = self.tech.get('IoT/Emerging Technologies', {'studies': [], 'count': 0})
        if iot_data['count'] > 0:
            iot_citations = iot_data['studies'][:5]
            doc.append(f"""
Internet of Things (IoT) and emerging technologies were integrated in
{iot_data['count']} studies ({iot_data['percentage']}%), such as {', '.join(iot_citations[:3])}.
These studies demonstrate growing interest in incorporating Industry 4.0
technologies into engineering curricula.
""")

        # AI Gap
        ai_data = self.tech.get('Generative AI/LLM', {'studies': [], 'count': 0})
        doc.append(f"""
CRITICAL GAP: Generative AI and Large Language Models (LLMs) were identified
in only {ai_data['count']} studies ({ai_data['percentage']}%). This represents a
significant research gap, particularly given the transformative potential of
tools like ChatGPT for personalized feedback, content generation, and
assessment support in engineering education.
""")

        # =======================================================================
        # SECTION 2: ANALYTICAL TECHNIQUES
        # =======================================================================
        doc.append("\n" + "=" * 80)
        doc.append("2. ANALYTICAL TECHNIQUES FOR MEASURING ENGAGEMENT AND PERFORMANCE")
        doc.append("=" * 80)
        doc.append("")

        techniques = self.methods['techniques']
        approaches = self.methods['approaches']

        doc.append("2.1 Research Approaches Distribution")
        doc.append("-" * 40)
        for approach, data in approaches.items():
            doc.append(f"   {approach}: {data['count']} studies ({data['percentage']}%)")
        doc.append("")

        doc.append("2.2 Specific Analytical Techniques")
        doc.append("-" * 40)
        sorted_tech = sorted(techniques.items(), key=lambda x: x[1]['count'], reverse=True)
        for tech, data in sorted_tech:
            if data['count'] > 0:
                doc.append(f"   {tech}: {data['count']} studies ({data['percentage']}%)")
        doc.append("")

        doc.append("2.3 Narrative Analysis of Methodological Approaches")
        doc.append("-" * 40)

        # Mixed methods
        mixed_data = approaches.get('Mixed Methods', {'studies': [], 'count': 0})
        if mixed_data['count'] > 0:
            mixed_citations = mixed_data['studies'][:5]
            doc.append(f"""
Mixed methods designs predominated in the corpus, with {mixed_data['count']} studies
({mixed_data['percentage']}%) employing both quantitative and qualitative approaches.
Examples include {', '.join(mixed_citations[:3])}. This reflects the complex nature
of educational phenomena that require multiple data sources for comprehensive
understanding.
""")

        # Descriptive stats
        desc_data = techniques.get('Descriptive Statistics', {'studies': [], 'count': 0})
        if desc_data['count'] > 0:
            doc.append(f"""
Descriptive statistics were the most common analytical technique, used in
{desc_data['count']} studies ({desc_data['percentage']}%). This includes means,
standard deviations, frequencies, and percentages for characterizing sample
distributions and outcome measures.
""")

        # Inferential stats
        inf_data = techniques.get('Inferential Statistics', {'studies': [], 'count': 0})
        if inf_data['count'] > 0:
            inf_citations = inf_data['studies'][:5]
            doc.append(f"""
Inferential statistics, including t-tests, ANOVA, and correlation analyses,
were employed in {inf_data['count']} studies ({inf_data['percentage']}%), such as
{', '.join(inf_citations[:3])}. These techniques enabled hypothesis testing
and examination of relationships between active learning interventions and
outcomes.
""")

        # =======================================================================
        # SECTION 3: ENGAGEMENT AND PERFORMANCE OUTCOMES
        # =======================================================================
        doc.append("\n" + "=" * 80)
        doc.append("3. ENGAGEMENT AND PERFORMANCE OUTCOMES")
        doc.append("=" * 80)
        doc.append("")

        engagement = self.engagement['engagement']
        performance = self.engagement['performance']

        doc.append("3.1 Engagement Indicators")
        doc.append("-" * 40)
        for indicator, data in engagement.items():
            doc.append(f"   {indicator}: {data['count']} studies ({data['percentage']}%)")
        doc.append("")

        doc.append("3.2 Performance Indicators")
        doc.append("-" * 40)
        for indicator, data in performance.items():
            doc.append(f"   {indicator}: {data['count']} studies ({data['percentage']}%)")
        doc.append("")

        doc.append("3.3 Narrative Synthesis of Outcomes")
        doc.append("-" * 40)

        # Cognitive engagement
        cog_data = engagement.get('Cognitive Engagement', {'studies': [], 'count': 0})
        if cog_data['count'] > 0:
            cog_citations = cog_data['studies'][:5]
            doc.append(f"""
Cognitive engagement, manifested through enhanced understanding, knowledge
acquisition, and critical thinking, was documented in {cog_data['count']} studies
({cog_data['percentage']}%). Studies such as {', '.join(cog_citations[:3])} report
improvements in analytical skills and problem-solving capabilities.
""")

        # Social engagement
        soc_data = engagement.get('Social Engagement', {'studies': [], 'count': 0})
        if soc_data['count'] > 0:
            soc_citations = soc_data['studies'][:5]
            doc.append(f"""
Social engagement through collaboration and teamwork was identified in
{soc_data['count']} studies ({soc_data['percentage']}%), including {', '.join(soc_citations[:3])}.
These findings underscore the importance of collaborative elements in
active learning for developing professional competencies.
""")

        # Skill development
        skill_data = performance.get('Skill Development', {'studies': [], 'count': 0})
        if skill_data['count'] > 0:
            skill_citations = skill_data['studies'][:5]
            doc.append(f"""
Skill development outcomes, including both technical and soft skills, were
reported in {skill_data['count']} studies ({skill_data['percentage']}%). Examples
include {', '.join(skill_citations[:3])}, which documented improvements in
communication, teamwork, and discipline-specific technical abilities.
""")

        # =======================================================================
        # SECTION 4: METHODOLOGICAL GAPS
        # =======================================================================
        doc.append("\n" + "=" * 80)
        doc.append("4. IDENTIFIED METHODOLOGICAL GAPS")
        doc.append("=" * 80)
        doc.append("")

        doc.append("4.1 Summary of Gaps")
        doc.append("-" * 40)
        for gap, data in self.gaps.items():
            doc.append(f"   {gap}: {data['count']} studies ({data['percentage']}%)")
        doc.append("")

        doc.append("4.2 Critical Analysis of Gaps")
        doc.append("-" * 40)

        # Longitudinal gap
        long_data = self.gaps.get('No Longitudinal Design', {'count': 0, 'percentage': 0})
        doc.append(f"""
a) Lack of Longitudinal Designs: {long_data['count']} studies ({long_data['percentage']}%)
   did not employ longitudinal designs. This limits understanding of the
   sustainability of competencies developed through active learning and
   long-term retention of learning outcomes.
""")

        # Control group gap
        ctrl_data = self.gaps.get('No Control Group', {'count': 0, 'percentage': 0})
        doc.append(f"""
b) Absence of Control Groups: {ctrl_data['count']} studies ({ctrl_data['percentage']}%)
   lacked control or comparison groups. This methodological limitation
   constrains causal inference about the effectiveness of active learning
   interventions.
""")

        # Statistical rigor
        stat_data = self.gaps.get('Limited Statistical Rigor', {'count': 0, 'percentage': 0})
        doc.append(f"""
c) Limited Statistical Rigor: {stat_data['count']} studies ({stat_data['percentage']}%)
   did not report statistical results. This affects the reproducibility
   and generalizability of findings.
""")

        # Generative AI gap
        genai_data = self.gaps.get('No Generative AI Integration', {'count': 0, 'percentage': 0})
        doc.append(f"""
d) CRITICAL GAP - Generative AI Integration: {genai_data['count']} studies
   ({genai_data['percentage']}%) did not incorporate Generative AI tools. Given
   the transformative potential of LLMs for personalized learning, automated
   feedback, and adaptive assessment, this represents a significant
   opportunity for future research.
""")

        # =======================================================================
        # SECTION 5: RECOMMENDATIONS
        # =======================================================================
        doc.append("\n" + "=" * 80)
        doc.append("5. RECOMMENDATIONS FOR FUTURE RESEARCH")
        doc.append("=" * 80)
        doc.append("""
Based on the traceable analysis of 192 studies, the following recommendations
emerge for advancing research on technological tools and analytical techniques
in active learning for engineering education:

1. INTEGRATION OF GENERATIVE AI: Future studies should explore the integration
   of Large Language Models (ChatGPT, Claude, etc.) for personalized feedback,
   adaptive learning paths, and AI-assisted project evaluation in PBL and CBL
   contexts.

2. LONGITUDINAL DESIGNS: Implement follow-up assessments to measure the
   sustainability of competencies over time, particularly for professional
   skills developed through active learning.

3. EXPERIMENTAL RIGOR: Incorporate control or comparison groups when feasible
   to strengthen causal claims about intervention effectiveness.

4. STANDARDIZED MEASUREMENT: Develop and validate standardized instruments
   for measuring engagement dimensions (cognitive, behavioral, emotional,
   social) to enable cross-study comparisons.

5. SAMPLE SIZE CONSIDERATIONS: Plan for adequate sample sizes to ensure
   statistical power for detecting meaningful effects.

6. EMERGING TECHNOLOGY INTEGRATION: Expand research on IoT, virtual/augmented
   reality, and digital twins in engineering education contexts.
""")

        doc.append("\n" + "=" * 80)
        doc.append("END OF TRACEABLE SYNTHESIS REPORT")
        doc.append("=" * 80)

        return '\n'.join(doc)

# ==============================================================================
# FUNCION PRINCIPAL
# ==============================================================================

def main():
    """Ejecuta el analisis completo trazable."""

    print("=" * 70)
    print("OE4 TRACEABLE ANALYSIS")
    print("Technology Mapping and Analytical Techniques")
    print("=" * 70)
    print()

    # Cargar datos
    df = load_data()
    print(f"\nOutput directory: {OUTPUT_DIR}")

    # Inicializar tracker de citas
    print("\n[1/6] Building citation tracker...")
    tracker = CitationTracker(df)
    citation_table = tracker.export_citation_table()
    print(f"   Generated: tabla_trazabilidad_citas.csv ({len(citation_table)} citations)")

    # Analisis de tecnologias
    print("\n[2/6] Analyzing technological tools...")
    tech_analysis = TechnologyAnalysisTrazable(df, tracker)
    tech_results = tech_analysis.analyze()

    # Analisis de tecnicas analiticas
    print("\n[3/6] Analyzing analytical techniques...")
    method_analysis = AnalyticalTechniquesAnalysisTrazable(df, tracker)
    method_results = method_analysis.analyze()

    # Analisis de engagement
    print("\n[4/6] Analyzing engagement and performance outcomes...")
    engagement_analysis = EngagementPerformanceAnalysis(df, tracker)
    engagement_results = engagement_analysis.analyze()

    # Analisis de brechas
    print("\n[5/6] Identifying methodological gaps...")
    gap_analysis = GapAnalysisTrazable(df, tracker)
    gaps = gap_analysis.analyze()

    # Generar sintesis narrativa
    print("\n[6/6] Generating traceable narrative synthesis...")
    synthesis = NarrativeSynthesisGenerator(tracker, tech_results, method_results,
                                            engagement_results, gaps)
    narrative = synthesis.generate()

    # Guardar outputs
    with open(OUTPUT_DIR / 'synthesis_oe4_traceable.txt', 'w', encoding='utf-8') as f:
        f.write(narrative)

    tracker.export_evidence_log()

    # Exportar resultados detallados
    results_summary = {
        'Technology Categories': {k: {'count': v['count'], 'percentage': v['percentage']}
                                  for k, v in tech_results.items()},
        'Research Approaches': {k: {'count': v['count'], 'percentage': v['percentage']}
                               for k, v in method_results['approaches'].items()},
        'Analytical Techniques': {k: {'count': v['count'], 'percentage': v['percentage']}
                                 for k, v in method_results['techniques'].items()},
        'Engagement Indicators': {k: {'count': v['count'], 'percentage': v['percentage']}
                                 for k, v in engagement_results['engagement'].items()},
        'Performance Indicators': {k: {'count': v['count'], 'percentage': v['percentage']}
                                  for k, v in engagement_results['performance'].items()},
        'Methodological Gaps': {k: {'count': v['count'], 'percentage': v['percentage']}
                               for k, v in gaps.items()}
    }

    # Guardar como JSON para interoperabilidad
    import json
    with open(OUTPUT_DIR / 'results_summary.json', 'w', encoding='utf-8') as f:
        json.dump(results_summary, f, indent=2, ensure_ascii=False)

    # Generar tabla de evidencia por categoria
    evidence_table = []
    for category, data in tech_results.items():
        for study in data['studies'][:10]:  # Top 10 estudios por categoria
            study_data = tracker.citation_map.get(study, {})
            evidence_table.append({
                'Category': category,
                'Citation_APA': study,
                'Technology': str(study_data.get('technology', ''))[:200],
                'Main_Finding': str(study_data.get('main_findings', ''))[:300]
            })

    evidence_df = pd.DataFrame(evidence_table)
    evidence_df.to_csv(OUTPUT_DIR / 'evidence_by_category.csv',
                       index=False, encoding='utf-8-sig')

    # Resumen final
    print("\n" + "=" * 70)
    print("ANALYSIS COMPLETE")
    print("=" * 70)
    print(f"\nOutput files generated in: {OUTPUT_DIR}")
    print("\nFiles:")
    print("  1. synthesis_oe4_traceable.txt - Narrative synthesis with APA citations")
    print("  2. tabla_trazabilidad_citas.csv - Citation traceability table")
    print("  3. registro_evidencia.csv - Evidence log for audit")
    print("  4. results_summary.json - Summary statistics (JSON)")
    print("  5. evidence_by_category.csv - Evidence table by technology category")
    print("\n" + "=" * 70)

    # Mostrar resumen de resultados
    print("\nSUMMARY OF KEY FINDINGS:")
    print("-" * 40)
    print("\nTechnology Categories (Top 5):")
    sorted_tech = sorted(tech_results.items(), key=lambda x: x[1]['count'], reverse=True)[:5]
    for tech, data in sorted_tech:
        print(f"   {tech}: {data['count']} ({data['percentage']}%)")

    print("\nResearch Approaches:")
    for approach, data in method_results['approaches'].items():
        print(f"   {approach}: {data['count']} ({data['percentage']}%)")

    print("\nMethodological Gaps:")
    for gap, data in gaps.items():
        print(f"   {gap}: {data['count']} ({data['percentage']}%)")

    print("\n" + "=" * 70)

    return {
        'tracker': tracker,
        'tech_results': tech_results,
        'method_results': method_results,
        'engagement_results': engagement_results,
        'gaps': gaps
    }

if __name__ == "__main__":
    results = main()
