#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Example Analyzer - Semantic Analysis for Few-Shot Example Consolidation
=========================================================================

Módulo reutilizable para analizar similitud semántica entre ejemplos few-shot
y detectar redundancia en cualquier revisión sistemática.

Funcionalidades:
- Generación de embeddings semánticos
- Clustering jerárquico por similitud
- Detección de redundancia
- Scoring de representatividad
- Análisis de cobertura de patrones
"""

import os
import json
import numpy as np
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from collections import defaultdict
import requests
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Example:
    """Estructura de datos para un ejemplo few-shot."""
    example_id: str
    title: str
    abstract: str
    decision: str  # INCLUDE or EXCLUDE
    score: float
    justification: str

    def get_text_for_embedding(self) -> str:
        """Combina campos relevantes para análisis semántico."""
        return f"Title: {self.title}\n\nAbstract: {self.abstract}\n\nJustification: {self.justification}"

    def get_category(self) -> str:
        """Categoriza el ejemplo según su score."""
        if self.decision == "INCLUDE":
            if self.score >= 0.85:
                return "INCLUDE_clear"
            elif self.score >= 0.70:
                return "INCLUDE_moderate"
            else:
                return "INCLUDE_borderline"
        else:  # EXCLUDE
            if self.score <= 0.19:
                return "EXCLUDE_clear"
            elif self.score <= 0.44:
                return "EXCLUDE_moderate"
            else:
                return "EXCLUDE_borderline"

    def get_exclusion_pattern(self) -> str:
        """Detecta patrón de exclusión del justification."""
        if self.decision == "INCLUDE":
            return "N/A"

        just_lower = self.justification.lower()

        # Patrones comunes de exclusión
        if any(kw in just_lower for kw in ["mechanical", "deployable", "folding", "origami", "structure"]):
            return "mechanical_focus"
        elif any(kw in just_lower for kw in ["review", "survey", "meta-analysis", "literature"]):
            return "secondary_study"
        elif any(kw in just_lower for kw in ["3d print", "manufacturing", "fabrication", "material"]):
            return "manufacturing_focus"
        elif any(kw in just_lower for kw in ["energy harvest", "rectenna", "power"]):
            return "application_mismatch"
        elif any(kw in just_lower for kw in ["solar panel", "integration", "feasibility"]):
            return "integration_focus"
        elif any(kw in just_lower for kw in ["ambiguous", "insufficient", "unclear"]):
            return "ambiguous_abstract"
        else:
            return "other"


@dataclass
class SimilarityCluster:
    """Cluster de ejemplos similares."""
    examples: List[Example]
    avg_similarity: float
    pattern_type: str
    recommendation: str
    examples_to_keep: List[str]
    examples_to_remove: List[str]


class ExampleAnalyzer:
    """Analizador de similitud semántica para ejemplos few-shot."""

    def __init__(self, provider: str = 'openrouter', model: str = 'text-embedding-3-small'):
        """
        Initialize analyzer.

        Args:
            provider: 'openrouter' or 'openai'
            model: embedding model name
        """
        self.provider = provider
        self.model = model

        if provider == 'openrouter':
            self.api_key = os.getenv('OPENROUTER_API_KEY')
            self.api_url = 'https://openrouter.ai/api/v1/embeddings'
        else:  # openai
            self.api_key = os.getenv('OPENAI_API_KEY')
            self.api_url = 'https://api.openai.com/v1/embeddings'

        if not self.api_key:
            raise ValueError(f"{provider.upper()}_API_KEY not found in .env file")

    def get_embedding(self, text: str) -> np.ndarray:
        """
        Obtener embedding de un texto.

        Args:
            text: Texto a embebir

        Returns:
            Vector embedding como numpy array
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        if self.provider == 'openrouter':
            headers["HTTP-Referer"] = "https://github.com/screening-tool"
            headers["X-Title"] = "Example Analyzer"

        payload = {
            "model": self.model if self.provider == 'openai' else f"openai/{self.model}",
            "input": text
        }

        try:
            response = requests.post(self.api_url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            result = response.json()
            embedding = result['data'][0]['embedding']
            return np.array(embedding)
        except Exception as e:
            raise Exception(f"Error getting embedding: {str(e)}")

    def compute_similarity(self, emb1: np.ndarray, emb2: np.ndarray) -> float:
        """Calcula similitud coseno entre dos embeddings."""
        return float(np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2)))

    def compute_similarity_matrix(self, examples: List[Example]) -> np.ndarray:
        """
        Computa matriz de similitud para todos los ejemplos.

        Args:
            examples: Lista de ejemplos

        Returns:
            Matriz de similitud NxN
        """
        n = len(examples)
        embeddings = []

        print(f"\n[INFO] Computing embeddings for {n} examples...")
        for i, ex in enumerate(examples, 1):
            text = ex.get_text_for_embedding()
            emb = self.get_embedding(text)
            embeddings.append(emb)
            print(f"  [{i}/{n}] Example {ex.example_id}: {len(emb)}-dim embedding")

        print("\n[INFO] Computing similarity matrix...")
        similarity_matrix = np.zeros((n, n))
        for i in range(n):
            for j in range(i, n):
                sim = self.compute_similarity(embeddings[i], embeddings[j])
                similarity_matrix[i][j] = sim
                similarity_matrix[j][i] = sim

        return similarity_matrix

    def find_redundant_clusters(
        self,
        examples: List[Example],
        similarity_matrix: np.ndarray,
        threshold: float = 0.85
    ) -> List[SimilarityCluster]:
        """
        Encuentra clusters de ejemplos redundantes.

        Args:
            examples: Lista de ejemplos
            similarity_matrix: Matriz de similitud
            threshold: Umbral de similitud para considerar redundancia

        Returns:
            Lista de clusters redundantes
        """
        n = len(examples)
        visited = set()
        clusters = []

        for i in range(n):
            if i in visited:
                continue

            # Encontrar ejemplos similares
            similar_indices = []
            for j in range(n):
                if i != j and similarity_matrix[i][j] >= threshold:
                    similar_indices.append(j)

            if similar_indices:
                # Crear cluster
                cluster_indices = [i] + similar_indices
                cluster_examples = [examples[idx] for idx in cluster_indices]

                # Calcular similitud promedio
                similarities = []
                for idx1 in cluster_indices:
                    for idx2 in cluster_indices:
                        if idx1 < idx2:
                            similarities.append(similarity_matrix[idx1][idx2])
                avg_sim = np.mean(similarities) if similarities else 1.0

                # Detectar patrón común
                patterns = [ex.get_exclusion_pattern() if ex.decision == "EXCLUDE" else "INCLUDE"
                           for ex in cluster_examples]
                pattern_type = max(set(patterns), key=patterns.count)

                # Seleccionar mejor representante
                best_idx = self._select_best_representative(cluster_examples)
                examples_to_keep = [cluster_examples[best_idx].example_id]
                examples_to_remove = [ex.example_id for j, ex in enumerate(cluster_examples) if j != best_idx]

                recommendation = f"Keep Example {examples_to_keep[0]} (best representative)"

                cluster = SimilarityCluster(
                    examples=cluster_examples,
                    avg_similarity=float(avg_sim),
                    pattern_type=pattern_type,
                    recommendation=recommendation,
                    examples_to_keep=examples_to_keep,
                    examples_to_remove=examples_to_remove
                )
                clusters.append(cluster)

                # Marcar como visitados
                for idx in cluster_indices:
                    visited.add(idx)

        return clusters

    def _select_best_representative(self, examples: List[Example]) -> int:
        """
        Selecciona el mejor representante de un cluster.

        Criterios:
        1. Abstract más largo (más completo)
        2. Justificación más detallada
        3. Score más alto/bajo (extremos son más claros)

        Returns:
            Índice del mejor representante
        """
        scores = []
        for ex in examples:
            score = 0.0

            # Longitud de abstract (normalizado)
            score += len(ex.abstract) / 1000.0

            # Longitud de justification (normalizado)
            score += len(ex.justification) / 500.0

            # Claridad del score (extremos son mejores)
            if ex.decision == "INCLUDE":
                score += ex.score  # Mayor score INCLUDE es mejor
            else:
                score += (1.0 - ex.score)  # Menor score EXCLUDE es mejor

            # Bonus si cita frases específicas del abstract
            if '"' in ex.justification or '>' in ex.justification:
                score += 0.5

            scores.append(score)

        return int(np.argmax(scores))

    def analyze_coverage(self, examples: List[Example]) -> Dict:
        """
        Analiza cobertura de patrones en los ejemplos.

        Returns:
            Diccionario con estadísticas de cobertura
        """
        coverage = {
            "total": len(examples),
            "by_decision": defaultdict(int),
            "by_category": defaultdict(int),
            "by_pattern": defaultdict(int),
            "score_distribution": {
                "0.0-0.2": 0,
                "0.2-0.4": 0,
                "0.4-0.6": 0,
                "0.6-0.8": 0,
                "0.8-1.0": 0
            }
        }

        for ex in examples:
            coverage["by_decision"][ex.decision] += 1
            coverage["by_category"][ex.get_category()] += 1

            if ex.decision == "EXCLUDE":
                pattern = ex.get_exclusion_pattern()
                coverage["by_pattern"][pattern] += 1

            # Score distribution
            if ex.score < 0.2:
                coverage["score_distribution"]["0.0-0.2"] += 1
            elif ex.score < 0.4:
                coverage["score_distribution"]["0.2-0.4"] += 1
            elif ex.score < 0.6:
                coverage["score_distribution"]["0.4-0.6"] += 1
            elif ex.score < 0.8:
                coverage["score_distribution"]["0.6-0.8"] += 1
            else:
                coverage["score_distribution"]["0.8-1.0"] += 1

        return dict(coverage)

    def identify_gaps(self, coverage: Dict) -> List[str]:
        """
        Identifica gaps en la cobertura de patrones.

        Args:
            coverage: Diccionario de cobertura

        Returns:
            Lista de gaps detectados
        """
        gaps = []

        # Verificar distribución de scores
        if coverage["score_distribution"]["0.0-0.2"] == 0:
            gaps.append("No examples with very low scores (0.0-0.2) - very clear EXCLUDE cases")

        if coverage["score_distribution"]["0.6-0.8"] == 0:
            gaps.append("No examples with moderate-high scores (0.6-0.8) - moderate INCLUDE cases")

        # Verificar balance INCLUDE/EXCLUDE
        include_count = coverage["by_decision"].get("INCLUDE", 0)
        exclude_count = coverage["by_decision"].get("EXCLUDE", 0)

        if include_count < 3:
            gaps.append(f"Too few INCLUDE examples ({include_count}) - recommend at least 3")

        if exclude_count < 3:
            gaps.append(f"Too few EXCLUDE examples ({exclude_count}) - recommend at least 3")

        # Verificar diversidad de patrones de exclusión
        exclude_patterns = set(coverage["by_pattern"].keys())
        common_patterns = {"mechanical_focus", "secondary_study", "application_mismatch", "ambiguous_abstract"}
        missing_patterns = common_patterns - exclude_patterns

        if missing_patterns:
            gaps.append(f"Missing exclusion patterns: {', '.join(missing_patterns)}")

        # Verificar casos borderline
        borderline_count = sum(1 for cat in coverage["by_category"].keys() if "borderline" in cat)
        if borderline_count < 2:
            gaps.append(f"Too few borderline examples ({borderline_count}) - recommend at least 2")

        return gaps
