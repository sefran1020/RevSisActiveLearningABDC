"""
Systematic Review LLM Analyzer - INDUCTIVE & UNBIASED APPROACH
================================================================
Unbiased thematic discovery from extracted systematic review data.

KEY PRINCIPLES:
- NO predefined categories or themes
- NO domain-specific assumptions
- Purely data-driven emergent analysis (inductive approach)
- Smart column filtering (excludes metadata and sparse data)
- Automatic detection and exclusion of "not mentioned" values
- Works with ANY systematic review dataset

DATA QUALITY FILTERS:
1. Explicit exclusion: Metadata columns (authors, title, year)
2. Data completeness: Minimum valid data ratio (default 30%)
3. Information richness: Maximum "not mentioned" ratio (default 70%)
4. Administrative patterns: Auto-excludes _archivo, _chunks, _estado, etc.

VERSION: 3.2 Inductive
APPROACH: Bottom-up thematic discovery from extracted data
LANGUAGE: Auto-detects from data (English/Spanish)

Requirements:
- pip install openai pandas numpy tiktoken python-dotenv openpyxl tqdm
- Environment variable: OPENAI_API_KEY, OPENROUTER_API_KEY, DEEPSEEK_API_KEY, or MOONSHOT_API_KEY

Usage:
    # Basic usage with default filters
    python analisis_v3_inductive.py baseInfo.csv columnas.txt

    # Custom quality thresholds
    python analisis_v3_inductive.py baseInfo.csv columnas.txt --min-valid-ratio 0.5

    # With specific LLM provider
    python analisis_v3_inductive.py baseInfo.csv columnas.txt --provider deepseek

    # With Kimi (MoonshotAI) provider
    python analisis_v3_inductive.py baseInfo.csv columnas.txt --provider kimi

    # Non-interactive mode
    python analisis_v3_inductive.py baseInfo.csv columnas.txt --no-interactive
"""

import os
import sys
import json
import pandas as pd
import numpy as np
from openai import OpenAI
from typing import List, Dict, Tuple, Optional
from datetime import datetime
import time
import tiktoken
from dotenv import load_dotenv
from tqdm import tqdm
import argparse
from pathlib import Path

# Load environment variables
load_dotenv()


class InductiveSystematicReviewAnalyzer:
    """
    Purely inductive analyzer for systematic review databases.
    Discovers themes emergently without predefined categories.
    """

    # LLM Provider Configuration
    PROVEEDOR_LLM: Optional[str] = None
    MODELO: Optional[str] = None
    BASE_URL: Optional[str] = None
    API_KEY_ENV_VAR: Optional[str] = None

    # Token configuration
    TOKENS_CONTEXTO_TOTAL = 200000
    TOKENS_CONTEXTO_EFECTIVO = 40000
    TOKENS_RESPUESTA_MAX = 8000
    TOKENS_PROMPT_OVERHEAD = 1000
    TEMPERATURA = 0.3

    def __init__(self,
                 data_path: str,
                 columns_file: str = None,
                 proveedor: str = None,
                 modelo: str = None,
                 min_valid_ratio: float = 0.3,
                 cache_dir: str = ".cache_analysis",
                 exclude_columns: List[str] = None,
                 max_not_mentioned_ratio: float = 0.7):
        """
        Initialize inductive analyzer.

        Args:
            data_path: Path to CSV/Excel with systematic review data
            columns_file: Path to columns.txt (optional, auto-discovers if None)
            proveedor: LLM provider (None = auto-detect)
            modelo: Specific model (None = use recommended)
            min_valid_ratio: Minimum ratio of valid data to include column (default 0.3 = 30%)
            cache_dir: Directory for incremental checkpoints (default .cache_analysis)
            exclude_columns: List of columns to explicitly exclude from analysis
            max_not_mentioned_ratio: Maximum ratio of 'not mentioned' values allowed (default 0.7 = 70%)
        """
        print("="*80)
        print("INDUCTIVE SYSTEMATIC REVIEW ANALYZER v3.2")
        print("Unbiased Thematic Discovery from Extracted Data")
        print("="*80)

        # Create cache directory for incremental saves
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        print(f"\n💾 Cache directory: {self.cache_dir.absolute()}")

        # Load data
        self.df = self._cargar_datos(data_path)

        # Discover available columns
        if columns_file and Path(columns_file).exists():
            print(f"\n📋 Reading column list from: {columns_file}")
            self.columnas_disponibles = self._leer_columnas_txt(columns_file)
        else:
            print(f"\n📋 Auto-discovering columns from dataset")
            self.columnas_disponibles = self.df.columns.tolist()

        # Configure exclusion criteria
        self.min_valid_ratio = min_valid_ratio
        self.max_not_mentioned_ratio = max_not_mentioned_ratio

        # Default excluded columns (metadata/administrative)
        default_excludes = [
            'gen.metadata.title',
            'gen.metadata.year',
            'gen.metadata.authors',
            'Autor-Year'
        ]

        if exclude_columns:
            self.exclude_columns = list(set(default_excludes + exclude_columns))
        else:
            self.exclude_columns = default_excludes

        print(f"\n🚫 Explicitly excluded columns ({len(self.exclude_columns)}):")
        for col in sorted(self.exclude_columns):
            print(f"   • {col}")

        # Filter valid columns (with sufficient data)
        self.columnas_validas = self._descubrir_columnas_validas()

        # Configure LLM provider
        self._configurar_proveedor(proveedor, modelo)

        # Verify API key
        api_key = os.getenv(self.API_KEY_ENV_VAR)
        if not api_key:
            raise ValueError(
                f"❌ {self.API_KEY_ENV_VAR} not found in environment variables.\n"
                f"   Set {self.API_KEY_ENV_VAR} in your .env file"
            )

        # Initialize OpenAI client
        if self.PROVEEDOR_LLM == "OpenRouter":
            self.client = OpenAI(
                api_key=api_key,
                base_url=self.BASE_URL,
                default_headers={
                    "HTTP-Referer": "https://github.com/systematic-review",
                    "X-Title": "Inductive Systematic Review Analyzer"
                }
            )
        elif self.PROVEEDOR_LLM == "OpenAI":
            self.client = OpenAI(api_key=api_key)
        elif self.PROVEEDOR_LLM == "Kimi":
            self.client = OpenAI(api_key=api_key, base_url=self.BASE_URL)
        else:  # DeepSeek
            self.client = OpenAI(api_key=api_key, base_url=self.BASE_URL)

        # Initialize tokenizer
        try:
            self.tokenizer = tiktoken.encoding_for_model("gpt-4")
        except:
            self.tokenizer = tiktoken.get_encoding("cl100k_base")

        # Results storage
        self.resultados_fase1 = {}
        self.resultados_fase2 = {}
        self.objetivos_propuestos = []

        # Batch configuration
        self.batch_size_optimo = None
        self.tokens_por_registro_promedio = {}

        # Logging
        self.log_file = f"analisis_inductive_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        self.log_data = {
            'metadata': {
                'total_records': len(self.df),
                'start_date': datetime.now().isoformat(),
                'provider': self.PROVEEDOR_LLM,
                'model': self.MODELO,
                'approach': 'inductive_unbiased',
                'valid_columns': len(self.columnas_validas),
                'min_valid_ratio': min_valid_ratio
            },
            'operations': []
        }

        print(f"\n✓ Dataset loaded: {len(self.df)} records")
        print(f"✓ Total columns: {len(self.df.columns)}")
        print(f"✓ Valid columns (>{min_valid_ratio*100:.0f}% data): {len(self.columnas_validas)}")
        print(f"✓ LLM Provider: {self.PROVEEDOR_LLM}")
        print(f"✓ Model: {self.MODELO}")
        print(f"✓ Analysis approach: INDUCTIVE (unbiased)")
        print(f"✓ Incremental saves: ENABLED (every batch + column)")

    def _leer_columnas_txt(self, filepath: str) -> List[str]:
        """Read column names from columnas.txt file."""
        with open(filepath, 'r', encoding='utf-8') as f:
            columnas = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        print(f"   Loaded {len(columnas)} column names from file")
        return columnas

    def _cargar_datos(self, data_path: str) -> pd.DataFrame:
        """Load data from CSV or Excel."""
        archivo = Path(data_path)

        if not archivo.exists():
            raise FileNotFoundError(f"❌ File not found: {data_path}")

        extension = archivo.suffix.lower()

        if extension == '.csv':
            print(f"📄 Loading CSV file: {archivo.name}")
            df = pd.read_csv(data_path, encoding='utf-8', sep=';')
        elif extension in ['.xlsx', '.xls']:
            print(f"📊 Loading Excel file: {archivo.name}")
            df = pd.read_excel(data_path, engine='openpyxl')
        else:
            raise ValueError(f"❌ Unsupported format: {extension}\n   Accepted: .csv, .xlsx, .xls")

        # Create 'Autor-Year' if not exists
        if 'Autor-Year' not in df.columns:
            # Try English metadata
            if 'gen.metadata.authors' in df.columns and 'gen.metadata.year' in df.columns:
                df['Autor-Year'] = df.apply(
                    lambda row: f"{str(row['gen.metadata.authors']).split(';')[0].strip()}-{row['gen.metadata.year']}"
                    if pd.notna(row['gen.metadata.authors']) and pd.notna(row['gen.metadata.year'])
                    else f"Study-{row.name+1}",
                    axis=1
                )
                print("  ✓ Created 'Autor-Year' from English metadata")
            # Try Spanish metadata
            elif 'gen.metadatos.autores2' in df.columns and 'gen.metadatos.year' in df.columns:
                df['Autor-Year'] = df.apply(
                    lambda row: f"{str(row['gen.metadatos.autores2']).split(';')[0].strip()}-{row['gen.metadatos.year']}"
                    if pd.notna(row['gen.metadatos.autores2']) and pd.notna(row['gen.metadatos.year'])
                    else f"Estudio-{row.name+1}",
                    axis=1
                )
                print("  ✓ Created 'Autor-Year' from Spanish metadata")
            else:
                df['Autor-Year'] = [f"Study-{i+1}" for i in range(len(df))]
                print("  ⚠️  Created 'Autor-Year' with indices (metadata not found)")

        return df

    def _descubrir_columnas_validas(self) -> List[str]:
        """
        Discover columns with sufficient valid data for inductive analysis.
        Excludes:
        - Explicitly excluded columns (metadata: title, authors, year)
        - Columns with too many null values
        - Columns with excessive "not mentioned" / "Not mentioned" values
        """
        print(f"\n🔍 DISCOVERING VALID COLUMNS (Data Quality Filters)")
        print("="*80)
        print(f"   Minimum valid data ratio: {self.min_valid_ratio*100:.0f}%")
        print(f"   Maximum 'not mentioned' ratio: {self.max_not_mentioned_ratio*100:.0f}%")
        print("="*80)

        columnas_validas = []
        columnas_rechazadas = {
            'excluded_explicitly': [],
            'insufficient_data': [],
            'excessive_not_mentioned': [],
            'not_in_dataframe': []
        }

        # Exclude administrative columns patterns
        exclude_patterns = ['_archivo', '_chunks', '_estado', '_fecha', '_modelo']

        for col in self.columnas_disponibles:
            # Skip if not in dataframe
            if col not in self.df.columns:
                columnas_rechazadas['not_in_dataframe'].append(col)
                continue

            # Skip explicitly excluded columns
            if col in self.exclude_columns:
                columnas_rechazadas['excluded_explicitly'].append(col)
                continue

            # Skip administrative columns by pattern
            if any(pattern in col for pattern in exclude_patterns):
                columnas_rechazadas['excluded_explicitly'].append(col)
                continue

            # Calculate valid data ratio
            total = len(self.df)
            valid = self.df[col].notna().sum()
            ratio = valid / total if total > 0 else 0

            # Check minimum valid data threshold
            if ratio < self.min_valid_ratio:
                columnas_rechazadas['insufficient_data'].append({
                    'col': col,
                    'ratio': ratio
                })
                continue

            # Check "not mentioned" ratio (case-insensitive)
            not_mentioned_count = 0
            for val in self.df[col].dropna():
                val_str = str(val).strip().lower()
                if val_str == 'not mentioned':
                    not_mentioned_count += 1

            not_mentioned_ratio = not_mentioned_count / valid if valid > 0 else 0

            # Reject if too many "not mentioned"
            if not_mentioned_ratio > self.max_not_mentioned_ratio:
                columnas_rechazadas['excessive_not_mentioned'].append({
                    'col': col,
                    'ratio': not_mentioned_ratio,
                    'count': not_mentioned_count,
                    'valid': valid
                })
                continue

            # Column passed all filters
            columnas_validas.append(col)
            print(f"  ✓ {col}")
            print(f"     Valid data: {valid}/{total} ({ratio*100:.1f}%)")
            print(f"     'Not mentioned': {not_mentioned_count}/{valid} ({not_mentioned_ratio*100:.1f}%)")

        # Print rejection summary
        print(f"\n📊 COLUMN FILTERING SUMMARY:")
        print(f"   ✓ Valid columns: {len(columnas_validas)}")
        print(f"   ✗ Rejected columns: {sum([
            len(columnas_rechazadas['excluded_explicitly']),
            len(columnas_rechazadas['insufficient_data']),
            len(columnas_rechazadas['excessive_not_mentioned'])
        ])}")

        if columnas_rechazadas['excluded_explicitly']:
            print(f"\n   📌 Explicitly excluded: {len(columnas_rechazadas['excluded_explicitly'])}")
            for col in columnas_rechazadas['excluded_explicitly'][:5]:
                print(f"      • {col}")
            if len(columnas_rechazadas['excluded_explicitly']) > 5:
                print(f"      ... and {len(columnas_rechazadas['excluded_explicitly'])-5} more")

        if columnas_rechazadas['insufficient_data']:
            print(f"\n   📉 Insufficient data (<{self.min_valid_ratio*100:.0f}%): {len(columnas_rechazadas['insufficient_data'])}")
            for item in columnas_rechazadas['insufficient_data'][:3]:
                print(f"      • {item['col']}: {item['ratio']*100:.1f}%")
            if len(columnas_rechazadas['insufficient_data']) > 3:
                print(f"      ... and {len(columnas_rechazadas['insufficient_data'])-3} more")

        if columnas_rechazadas['excessive_not_mentioned']:
            print(f"\n   🔇 Excessive 'not mentioned' (>{self.max_not_mentioned_ratio*100:.0f}%): {len(columnas_rechazadas['excessive_not_mentioned'])}")
            for item in columnas_rechazadas['excessive_not_mentioned'][:3]:
                print(f"      • {item['col']}: {item['count']}/{item['valid']} ({item['ratio']*100:.1f}%)")
            if len(columnas_rechazadas['excessive_not_mentioned']) > 3:
                print(f"      ... and {len(columnas_rechazadas['excessive_not_mentioned'])-3} more")

        print("="*80)

        return columnas_validas

    def _configurar_proveedor(self, proveedor: str = None, modelo: str = None):
        """Configure LLM provider with auto-detection."""
        if proveedor is None:
            if os.getenv("DEEPSEEK_API_KEY"):
                proveedor = "DeepSeek"
                print("  [Auto-detect] DeepSeek API key found - using DeepSeek R1")
            elif os.getenv("MOONSHOT_API_KEY"):
                proveedor = "Kimi"
                print("  [Auto-detect] Moonshot API key found - using Kimi K2 Thinking")
            elif os.getenv("OPENROUTER_API_KEY"):
                proveedor = "OpenRouter"
                print("  [Auto-detect] OpenRouter API key found - using Qwen QwQ")
            elif os.getenv("OPENAI_API_KEY"):
                proveedor = "OpenAI"
                print("  [Auto-detect] OpenAI API key found - using o1-preview")
            else:
                raise ValueError(
                    "❌ No valid API key found.\n"
                    "   Set DEEPSEEK_API_KEY, MOONSHOT_API_KEY, OPENROUTER_API_KEY, or OPENAI_API_KEY in .env file"
                )

        if proveedor.lower() == "deepseek":
            self.PROVEEDOR_LLM = "DeepSeek"
            self.API_KEY_ENV_VAR = "DEEPSEEK_API_KEY"
            self.BASE_URL = "https://api.deepseek.com"
            self.MODELO = modelo or "deepseek-reasoner"
            print("  ✓ Using DeepSeek R1 (reasoning model)")

        elif proveedor.lower() == "kimi":
            self.PROVEEDOR_LLM = "Kimi"
            self.API_KEY_ENV_VAR = "MOONSHOT_API_KEY"
            self.BASE_URL = "https://api.moonshot.cn/v1"
            self.MODELO = modelo or "moonshot-v1-128k"
            print(f"  ✓ Using Kimi {self.MODELO}")

        elif proveedor.lower() == "openrouter":
            self.PROVEEDOR_LLM = "OpenRouter"
            self.API_KEY_ENV_VAR = "OPENROUTER_API_KEY"
            self.BASE_URL = "https://openrouter.ai/api/v1"
            # Support multiple models via OpenRouter
            if modelo:
                self.MODELO = modelo
            else:
                self.MODELO = "qwen/qwq-32b-preview"

            # Detect model type for display
            if "kimi" in self.MODELO.lower():
                print(f"  ✓ Using {self.MODELO} via OpenRouter (Kimi K2 Thinking)")
            elif "qwen" in self.MODELO.lower():
                print(f"  ✓ Using {self.MODELO} via OpenRouter (Qwen reasoning model)")
            else:
                print(f"  ✓ Using {self.MODELO} via OpenRouter")

        elif proveedor.lower() == "openai":
            self.PROVEEDOR_LLM = "OpenAI"
            self.API_KEY_ENV_VAR = "OPENAI_API_KEY"
            self.BASE_URL = "https://api.openai.com/v1"
            self.MODELO = modelo or "o1-preview"
            print("  ✓ Using OpenAI o1-preview (reasoning model)")

        else:
            raise ValueError(f"❌ Unsupported provider: {proveedor}")

    # ============================================================================
    # INCREMENTAL CHECKPOINT SYSTEM
    # ============================================================================

    def _get_cache_path(self, tipo: str, identificador: str = None) -> Path:
        """Get cache file path for incremental checkpoints."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        if identificador:
            filename = f"{tipo}_{identificador}_{timestamp}.json"
        else:
            filename = f"{tipo}_{timestamp}.json"
        return self.cache_dir / filename

    def _save_incremental_batch(self, columna: str, lote_num: int, resultado: Dict):
        """Save individual batch result incrementally."""
        cache_file = self.cache_dir / f"batch_{self._safe_filename(columna)}_lote{lote_num}.json"
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump({
                'columna': columna,
                'lote': lote_num,
                'timestamp': datetime.now().isoformat(),
                'resultado': resultado
            }, f, indent=2, ensure_ascii=False)

    def _save_incremental_column(self, columna: str, resultado_completo: Dict):
        """Save complete column analysis incrementally."""
        cache_file = self.cache_dir / f"column_{self._safe_filename(columna)}_complete.json"
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump({
                'columna': columna,
                'timestamp': datetime.now().isoformat(),
                'resultado': resultado_completo
            }, f, indent=2, ensure_ascii=False)
        print(f"      💾 Column saved: {cache_file.name}")

    def _load_cached_column(self, columna: str) -> Optional[Dict]:
        """Load cached column result if exists."""
        cache_file = self.cache_dir / f"column_{self._safe_filename(columna)}_complete.json"
        if cache_file.exists():
            with open(cache_file, 'r', encoding='utf-8') as f:
                cached = json.load(f)
                print(f"      ♻️  Loaded from cache: {cache_file.name}")
                return cached['resultado']
        return None

    def _load_cached_batches(self, columna: str) -> List[Dict]:
        """Load all cached batch results for a column."""
        cached_batches = []
        pattern = f"batch_{self._safe_filename(columna)}_lote*.json"
        for cache_file in sorted(self.cache_dir.glob(pattern)):
            with open(cache_file, 'r', encoding='utf-8') as f:
                cached = json.load(f)
                cached_batches.append(cached['resultado'])
        return cached_batches

    def _safe_filename(self, text: str) -> str:
        """Convert text to safe filename."""
        return text.replace('/', '_').replace('\\', '_').replace('.', '_').replace(':', '_')

    def _clear_column_cache(self, columna: str):
        """Clear cache files for a specific column."""
        pattern = f"*{self._safe_filename(columna)}*.json"
        for cache_file in self.cache_dir.glob(pattern):
            cache_file.unlink()

    def list_cached_progress(self) -> Dict:
        """List all cached progress for resume capability."""
        cached_columns = []
        for cache_file in self.cache_dir.glob("column_*_complete.json"):
            with open(cache_file, 'r', encoding='utf-8') as f:
                cached = json.load(f)
                cached_columns.append({
                    'columna': cached['columna'],
                    'timestamp': cached['timestamp'],
                    'file': cache_file.name
                })

        cached_batches = {}
        for cache_file in self.cache_dir.glob("batch_*.json"):
            parts = cache_file.stem.split('_')
            if len(parts) >= 3:
                col_part = '_'.join(parts[1:-1])
                if col_part not in cached_batches:
                    cached_batches[col_part] = 0
                cached_batches[col_part] += 1

        return {
            'completed_columns': cached_columns,
            'partial_batches': cached_batches,
            'cache_dir': str(self.cache_dir.absolute())
        }

    # ============================================================================
    # BATCH SIZE CALCULATION
    # ============================================================================

    def calcular_batch_size_optimo(self,
                                     columnas: List[str],
                                     muestra_pct: float = 0.2) -> int:
        """Calculate optimal batch size based on token analysis."""
        print("\n" + "="*80)
        print("CALCULATING OPTIMAL BATCH SIZE")
        print("="*80)

        # Take random sample
        n_muestra = max(3, int(len(self.df) * muestra_pct))
        muestra = self.df.sample(n=min(n_muestra, len(self.df)), random_state=42)

        print(f"\n📊 Analyzing {len(muestra)} sample records ({muestra_pct*100:.0f}%)")

        tokens_por_columna = {}

        for columna in tqdm(columnas, desc="Analyzing tokens per column", unit="col"):
            if columna not in self.df.columns:
                continue

            datos_validos = muestra[columna].dropna()
            if len(datos_validos) == 0:
                continue

            tokens_lista = []
            for contenido in datos_validos:
                texto_completo = f"[{columna}]: {str(contenido)}"
                n_tokens = len(self.tokenizer.encode(texto_completo))
                tokens_lista.append(n_tokens)

            promedio = np.mean(tokens_lista)
            p95 = np.percentile(tokens_lista, 95)

            tokens_por_columna[columna] = {
                'promedio': promedio,
                'p95': p95,
                'min': min(tokens_lista),
                'max': max(tokens_lista)
            }

            print(f"\n   {columna}:")
            print(f"      Average tokens: {promedio:.0f}")
            print(f"      p95 tokens: {p95:.0f}")
            print(f"      Range: {min(tokens_lista):.0f} - {max(tokens_lista):.0f}")

        self.tokens_por_registro_promedio = tokens_por_columna

        # Use highest p95 for conservative calculation
        tokens_por_registro_peor_caso = max([info['p95'] for info in tokens_por_columna.values()])

        tokens_disponibles = (
            self.TOKENS_CONTEXTO_EFECTIVO
            - self.TOKENS_PROMPT_OVERHEAD
            - 500
        )

        batch_size = int(tokens_disponibles / tokens_por_registro_peor_caso)
        # Increased max batch size for better performance (30 -> 50)
        batch_size = max(5, min(batch_size, 50))

        self.batch_size_optimo = batch_size

        print("\n" + "─"*80)
        print(f"📐 OPTIMAL BATCH SIZE: {batch_size} records")
        print(f"   Based on: {tokens_por_registro_peor_caso:.0f} tokens/record (p95)")
        print(f"   Tokens per batch: ~{batch_size * tokens_por_registro_peor_caso:.0f}")
        print(f"   Estimated batches per column: {np.ceil(len(self.df) / batch_size):.0f}")
        print("─"*80)

        self.log_data['metadata']['batch_size_calculated'] = batch_size
        self.log_data['metadata']['tokens_per_record_p95'] = float(tokens_por_registro_peor_caso)

        return batch_size

    # ============================================================================
    # PHASE 1: INDUCTIVE DIMENSIONAL MAPPING (UNBIASED)
    # ============================================================================

    def fase1_mapeo_dimensional_inductivo(self,
                                          columnas_analizar: List[str] = None,
                                          batch_size: int = None,
                                          calcular_automatico: bool = True) -> Dict:
        """
        INDUCTIVE analysis: discovers themes WITHOUT predefined categories.

        Args:
            columnas_analizar: Columns to analyze (None = use all valid columns)
            batch_size: Fixed batch size (None = calculate automatically)
            calcular_automatico: If True, calculates optimal batch_size

        Returns:
            Phase 1 results with emergent themes
        """
        print("\n" + "="*80)
        print("PHASE 1: INDUCTIVE DIMENSIONAL MAPPING")
        print("Discovering emergent themes WITHOUT predefined categories")
        print("="*80)

        # Use all valid columns if not specified
        if columnas_analizar is None:
            columnas_analizar = self.columnas_validas
            print(f"\n📋 Analyzing ALL valid columns: {len(columnas_analizar)}")
        else:
            # Filter to only valid columns
            columnas_analizar = [col for col in columnas_analizar if col in self.columnas_validas]
            print(f"\n📋 Analyzing selected columns: {len(columnas_analizar)}")

        if len(columnas_analizar) == 0:
            print("❌ No valid columns to analyze")
            return {}

        # Calculate optimal batch size
        if batch_size is None and calcular_automatico:
            batch_size = self.calcular_batch_size_optimo(columnas_analizar)
        elif batch_size is None:
            batch_size = self._estimar_batch_size_simple()

        print(f"\n🔧 Analysis Configuration:")
        print(f"   • Batch size: {batch_size} records (CONSISTENT across all columns)")
        print(f"   • Columns to analyze: {len(columnas_analizar)}")
        print(f"   • Estimated batches per column: ~{np.ceil(len(self.df) / batch_size):.0f}")
        print(f"   • Total API calls (Phase 1): ~{len(columnas_analizar) * np.ceil(len(self.df) / batch_size):.0f}")
        print(f"   • Approach: INDUCTIVE (no predefined themes)")

        # Analyze each column
        for idx, columna in enumerate(columnas_analizar, 1):
            if columna not in self.df.columns:
                print(f"\n⚠️  Column '{columna}' not found, skipping...")
                continue

            print(f"\n{'─'*80}")
            print(f"[{idx}/{len(columnas_analizar)}] Analyzing: {columna}")
            print(f"{'─'*80}")

            resultado_columna = self._analizar_columna_inductivo(columna, batch_size)
            self.resultados_fase1[columna] = resultado_columna

            # Reduced sleep between columns (0.5s instead of 2s)
            time.sleep(0.5)

        # Save checkpoint
        self._guardar_checkpoint('fase1_inductive')

        print("\n✅ PHASE 1 COMPLETED (Inductive Analysis)")
        self._print_resumen_fase1()

        return self.resultados_fase1

    def _estimar_batch_size_simple(self) -> int:
        """Simple batch size estimation."""
        n_registros = len(self.df)
        if n_registros < 50:
            return 20
        elif n_registros < 150:
            return 15
        else:
            return 10

    def _analizar_columna_inductivo(self, columna: str, batch_size: int, use_cache: bool = True) -> Dict:
        """
        INDUCTIVE column analysis: NO predefined categories.
        Let themes emerge naturally from the data.

        Args:
            columna: Column name to analyze
            batch_size: Size of batches
            use_cache: If True, loads cached results if available
        """
        # Check if column already analyzed (complete cache)
        if use_cache:
            cached_result = self._load_cached_column(columna)
            if cached_result:
                print(f"   ✓ Using cached complete analysis")
                return cached_result

        # Prepare data (remove nulls) - use gen.Item as unique identifier
        columnas_extraer = [columna]
        if 'gen.Item' in self.df.columns:
            columnas_extraer.insert(0, 'gen.Item')

        datos = self.df[columnas_extraer].dropna(subset=[columna])

        if len(datos) == 0:
            print(f"   ⚠️  No valid data in this column")
            return {'categorias': [], 'n_validos': 0}

        print(f"   Valid records: {len(datos)}/{len(self.df)} ({len(datos)/len(self.df)*100:.1f}%)")

        # Divide into fixed-size batches
        n_lotes = int(np.ceil(len(datos) / batch_size))

        # Try to load cached batches
        if use_cache:
            categorias_por_lote = self._load_cached_batches(columna)
            if len(categorias_por_lote) > 0:
                print(f"   ♻️  Loaded {len(categorias_por_lote)} cached batches")
            else:
                categorias_por_lote = []
        else:
            categorias_por_lote = []

        print(f"   Batch size: {batch_size} | Total batches: {n_lotes} | Cached: {len(categorias_por_lote)}")

        # Process only missing batches
        for i in range(len(categorias_por_lote), n_lotes):
            inicio = i * batch_size
            fin = min((i + 1) * batch_size, len(datos))
            lote = datos.iloc[inicio:fin]

            print(f"   📦 Batch {i+1}/{n_lotes} (records {inicio+1}-{fin}, n={len(lote)})...", end=' ')

            # Prepare batch text
            texto_lote = self._preparar_texto_lote(lote, columna)

            # Call LLM with INDUCTIVE prompt (NO bias)
            prompt = self._construir_prompt_fase1_inductivo(columna, texto_lote, i+1, n_lotes, len(datos))

            try:
                respuesta = self._llamar_llm(prompt)
                categorias = self._extraer_categorias_json(respuesta)
                categorias_por_lote.append(categorias)

                n_cats = len(categorias.get('categorias', [])) if isinstance(categorias, dict) else 0
                print(f"✓ {n_cats} categories", end='')

                # SAVE INCREMENTALLY after each batch
                self._save_incremental_batch(columna, i+1, categorias)
                print(f" 💾")

                self._log_operacion('fase1_lote_inductivo', {
                    'columna': columna,
                    'lote': i+1,
                    'n_registros': len(lote),
                    'batch_size': batch_size,
                    'n_categorias': n_cats
                })

            except Exception as e:
                print(f"✗ Error: {str(e)}")
                print(f"      ⚠️  Progress saved. Re-run to continue from batch {i+1}")
                # Save what we have so far
                if len(categorias_por_lote) > 0:
                    partial_result = {
                        'n_lotes': n_lotes,
                        'n_validos': len(datos),
                        'batch_size_usado': batch_size,
                        'categorias_por_lote': categorias_por_lote,
                        'sintesis': {'error': f'Interrupted at batch {i+1}', 'partial': True}
                    }
                    self._save_incremental_column(columna, partial_result)
                raise  # Re-raise to stop execution

            # Reduced sleep for better performance (0.1s instead of 1s)
            time.sleep(0.1)

        # Synthesize all batches
        print(f"   🔄 Synthesizing {n_lotes} batches...")
        sintesis = self._sintetizar_lotes_inductivo(columna, categorias_por_lote)

        resultado_completo = {
            'n_lotes': n_lotes,
            'n_validos': len(datos),
            'batch_size_usado': batch_size,
            'categorias_por_lote': categorias_por_lote,
            'sintesis': sintesis
        }

        # SAVE COMPLETE COLUMN ANALYSIS
        self._save_incremental_column(columna, resultado_completo)

        # Clear individual batch caches (keep only complete)
        self._clear_column_cache(columna)
        # Re-save complete (after clearing batches)
        self._save_incremental_column(columna, resultado_completo)

        return resultado_completo

    def _preparar_texto_lote(self, lote: pd.DataFrame, columna: str) -> str:
        """Prepare formatted batch text with gen.Item as unique identifier."""
        textos = []
        for idx, row in lote.iterrows():
            gen_item = row.get('gen.Item', f'UNKNOWN-{idx}')
            contenido = str(row[columna])
            textos.append(f"[Item {gen_item}]: {contenido}")
        return "\n\n".join(textos)

    def _construir_prompt_fase1_inductivo(self, columna: str, texto_lote: str,
                                          num_lote: int, total_lotes: int,
                                          total_registros: int) -> str:
        """
        INDUCTIVE PROMPT: NO predefined categories, NO domain assumptions.
        Purely data-driven thematic analysis.
        """

        prompt = f"""You are an expert in INDUCTIVE qualitative analysis performing thematic discovery from systematic review data.

CRITICAL: Your analysis must be COMPLETELY DATA-DRIVEN. Do NOT impose predefined categories or make assumptions about the research domain.

ANALYSIS CONTEXT:
- Total studies in this systematic review: {total_registros}
- Field being analyzed: {columna}
- This is batch {num_lote} of {total_lotes}
- All batches use the same size for methodological consistency

DATA FROM BATCH {num_lote}:
{texto_lote}

INDUCTIVE THEMATIC ANALYSIS TASK:

1. READ THE DATA CAREFULLY without preconceptions
   - What themes, patterns, or concepts ACTUALLY appear in this data?
   - What are researchers discussing, measuring, or focusing on?
   - What language, terminology, and concepts are PRESENT in the text?

2. IDENTIFY 8-12 EMERGENT THEMES/CATEGORIES based SOLELY on what you observe:
   - Let themes emerge naturally from the data
   - Do NOT use predefined taxonomies or frameworks
   - Use the ACTUAL terminology found in the studies
   - Group similar concepts only if they clearly overlap in the data

3. FOR EACH EMERGENT CATEGORY provide:
   - `nombre`: Descriptive label using ACTUAL terminology from the data
   - `definicion`: Operational definition (2-3 lines) grounded in observed patterns
   - `ejemplos`: 2-3 SHORT direct quotes from the data that illustrate this theme
   - `estudios`: List of Item numbers (integers) that mention this theme (e.g., [1, 5, 12, 25])
   - `frecuencia_estimada`: High/Medium/Low in THIS batch
   - `conceptos_relacionados`: Related concepts or sub-themes observed

4. If you observe META-CATEGORIES (thematic groupings), indicate them

METHODOLOGICAL CONSTRAINTS:
- Base analysis ONLY on provided data (empirical evidence)
- Use terminology ACTUALLY PRESENT in the studies (not imposed frameworks)
- Differentiate between robust findings (multiple studies) and isolated mentions
- If quantitative data appears (rates, scores, percentages), report explicitly
- Maintain consistency with previous batch analysis when possible
- DO NOT assume domain knowledge (e.g., education technology, frameworks)
- Let the DATA reveal its own structure

OUTPUT:
Respond ONLY in JSON format (no additional text, no external reasoning blocks):
{{
  "categorias": [
    {{
      "nombre": "Descriptive name from actual data terminology",
      "definicion": "Clear operational definition grounded in observed patterns",
      "ejemplos": ["Direct quote 1", "Direct quote 2"],
      "estudios": [1, 5, 12, 25],
      "frecuencia_estimada": "High/Medium/Low",
      "conceptos_relacionados": ["Related concept A", "Related concept B"]
    }}
  ],
  "metacategorias": [
    {{
      "nombre": "Meta-category name",
      "categorias_incluidas": ["Category A", "Category B"]
    }}
  ],
  "observaciones_metodologicas": "Notes on emergent patterns, ambiguities, limitations of this batch, or unexpected findings"
}}
"""
        return prompt

    def _sintetizar_lotes_inductivo(self, columna: str, categorias_por_lote: List[Dict]) -> Dict:
        """Synthesize categories from multiple batches (inductive approach)."""

        print(f"   🔬 Final synthesis for '{columna}'...", end=' ')

        # Consolidate all categories
        todas_categorias = []
        for lote in categorias_por_lote:
            if 'categorias' in lote:
                todas_categorias.extend(lote['categorias'])

        if len(todas_categorias) == 0:
            print("✗ No categories to synthesize")
            return {'error': 'No valid categories'}

        # Prepare summary for synthesis (limit size)
        resumen = json.dumps(todas_categorias, indent=2, ensure_ascii=False)[:15000]

        prompt = f"""You are an expert consolidating INDUCTIVE qualitative analysis results.

CONTEXT:
You analyzed the field '{columna}' in {len(categorias_por_lote)} separate batches.
Now you must create a UNIFIED and COHERENT taxonomy based SOLELY on observed patterns.

CATEGORIES IDENTIFIED ACROSS ALL BATCHES:
{resumen}

SYNTHESIS TASK:

1. Consolidate similar/overlapping categories into unified categories
   - Eliminate redundancies but maintain specificity
   - If two categories are subtly different, keep them separate
   - Use terminology ACTUALLY PRESENT in the data (not imposed)

2. Organize into 2-3 level hierarchy maximum

3. For each consolidated category, indicate:
   - Approximate number of studies mentioning it
   - Whether it's a robust finding (multiple batches) or isolated

4. Identify the DOMINANT PATTERN in this dimension

CONSOLIDATION CRITERIA:
- Prioritize categories mentioned in multiple batches
- Maintain field-specific terminology AS OBSERVED
- If inconsistencies exist between batches, note them
- DO NOT impose external frameworks or assumptions

OUTPUT JSON:
{{
  "taxonomia_final": [
    {{
      "categoria_principal": "Consolidated category name",
      "n_estudios_aprox": "Number or range (e.g., '15-20')",
      "robustez": "High/Medium/Low (based on consistency across batches)",
      "subcategorias": ["Subcategory 1", "Subcategory 2"],
      "definicion_consolidada": "Definition integrating findings from all batches"
    }}
  ],
  "estadisticas": {{
    "total_categorias_principales": 0,
    "total_subcategorias": 0,
    "categorias_robustas": 0,
    "categorias_emergentes": 0
  }},
  "patron_dominante": "Description of the most recurrent pattern or theme in this dimension",
  "inconsistencias_notables": "Any contradiction or important variation between batches"
}}
"""

        try:
            respuesta = self._llamar_llm(prompt, max_tokens=6000)
            sintesis = self._extraer_categorias_json(respuesta)
            print("✓")
            return sintesis
        except Exception as e:
            print(f"✗ Error in synthesis: {e}")
            return {'error': str(e)}

    # ============================================================================
    # PHASE 2: INDUCTIVE CROSS-DIMENSIONAL ANALYSIS
    # ============================================================================

    def fase2_analisis_transversal_inductivo(self):
        """
        INDUCTIVE cross-dimensional analysis: identifies relationships
        between dimensions WITHOUT predefined hypotheses.
        """
        print("\n" + "="*80)
        print("PHASE 2: INDUCTIVE CROSS-DIMENSIONAL ANALYSIS")
        print("Discovering relationships WITHOUT predefined hypotheses")
        print("="*80)

        if not self.resultados_fase1:
            print("⚠️  Must execute Phase 1 first")
            return None

        # Prepare Phase 1 synthesis
        sintesis_fase1 = self._preparar_sintesis_fase1()

        print("\n🔍 Analyzing relationships between dimensions...")

        prompt = f"""You are an expert synthesizing findings from an INDUCTIVE systematic review analysis.

CRITICAL: Your synthesis must be PURELY DATA-DRIVEN. Do NOT impose theoretical frameworks or make assumptions about the research domain.

REVIEW CONTEXT:
- Systematic review analyzing {len(self.df)} studies
- INDUCTIVE approach: themes emerged from data without predefined categories
- All fields analyzed with consistent batch_size for methodological rigor

PHASE 1 SYNTHESIS (DIMENSIONAL ANALYSIS):
{sintesis_fase1}

INDUCTIVE CROSS-DIMENSIONAL SYNTHESIS TASK:

1. IDENTIFY RELATIONSHIPS BETWEEN DIMENSIONS (data-driven):
   - Which themes from different dimensions appear together in studies?
   - What patterns of association emerge naturally from the data?
   - Are there recurring configurations or combinations?
   - Do any dimensions show contradictory patterns?

2. CROSS-DIMENSIONAL PATTERNS:
   - Themes appearing in MULTIPLE dimensions (organic overlap)
   - Contradictions or tensions between different dimensions
   - Methodological gaps (lack of certain measurements, controls)
   - Notable asymmetries (some topics well-covered, others sparse)

3. IMPLICATIONS FOR RESEARCH OBJECTIVES:
   - What "analytical axes" emerge naturally from the data?
   - What research questions are implicit but unanswered?
   - Which dimensions have robust vs. limited coverage?
   - What natural groupings or structures appear in the literature?

OUTPUT JSON:
{{
  "relaciones_clave": [
    {{
      "dimension_A": "field name A",
      "dimension_B": "field name B",
      "naturaleza_relacion": "cause/association/contradiction/complementarity",
      "descripcion": "Detailed description of the relationship",
      "n_estudios_soporte": "Approximate number of studies evidencing this relationship",
      "robustez": "High/Medium/Low"
    }}
  ],
  "configuraciones_recurrentes": [
    {{
      "descripcion": "Description of recurring configuration",
      "componentes": ["component X", "context Y", "outcome Z"],
      "estudios_ejemplo": [1, 5, 12, 25],
      "frecuencia": "High/Medium/Low"
    }}
  ],
  "configuraciones_problematicas": [
    {{
      "descripcion": "...",
      "componentes": ["..."],
      "estudios_ejemplo": [8, 15, 32],
      "severidad": "High/Medium/Low"
    }}
  ],
  "ejes_analiticos_emergentes": [
    {{
      "eje": "Name of analytical axis",
      "justificacion": "Why this axis is important and which dimensions it crosses",
      "cobertura_estimada": "Approximate % of studies addressing this axis",
      "potencial_objetivo": "How it could be formulated as specific objective"
    }}
  ],
  "recomendacion_objetivos": "Narrative on how to organize specific objectives based on identified axes and data coverage"
}}
"""

        try:
            respuesta = self._llamar_llm(prompt, max_tokens=10000)
            self.resultados_fase2 = self._extraer_categorias_json(respuesta)

            self._log_operacion('fase2_completa_inductivo', {
                'n_relaciones': len(self.resultados_fase2.get('relaciones_clave', [])),
                'n_ejes_emergentes': len(self.resultados_fase2.get('ejes_analiticos_emergentes', []))
            })

            print("✅ PHASE 2 COMPLETED (Inductive)")
            self._print_resumen_fase2()
            self._guardar_checkpoint('fase2_inductive')

            return self.resultados_fase2

        except Exception as e:
            print(f"✗ Error in Phase 2: {e}")
            return None

    # ============================================================================
    # PHASE 3: DATA-DRIVEN OBJECTIVE CONSTRUCTION
    # ============================================================================

    def fase3_construccion_objetivos_inductivo(self, n_alternativas: int = 3):
        """
        DATA-DRIVEN objective construction: proposes objectives based
        SOLELY on empirical findings (not theoretical frameworks).
        """
        print("\n" + "="*80)
        print("PHASE 3: DATA-DRIVEN OBJECTIVE CONSTRUCTION")
        print("Proposals based SOLELY on empirical findings")
        print("="*80)

        if not self.resultados_fase2:
            print("⚠️  Must execute Phase 2 first")
            return None

        # Prepare complete context
        contexto = self._preparar_contexto_fase3()

        prompt = f"""You are an expert in EMPIRICAL research design.

COMPLETE ANALYSIS CONTEXT:
- Total studies: {len(self.df)}
- Batch size used: {self.batch_size_optimo} (consistent across all dimensions)
- Analysis completed: Phase 1 (dimensional) and Phase 2 (cross-dimensional)
- Approach: INDUCTIVE (themes emerged from data)

{contexto}

TASK:
Propose {n_alternativas} alternative objective formulations for this systematic review.

For each formulation, provide:
- 1 GENERAL OBJECTIVE (integrative synthesis of the study)
- 3-4 SPECIFIC OBJECTIVES (investigable dimensions)

MANDATORY CRITERIA FOR SPECIFIC OBJECTIVES:
1. Based on ROBUST findings from analysis (not aspirational)
2. Cover dimensions with >10 studies each
3. Investigable with available fields/data in the database
4. Do not overlap with each other (mutually exclusive)
5. Together cover >85% of the {len(self.df)} studies' content
6. Allow comparative or relational analysis (not just descriptive)
7. Aligned with analytical axes identified in Phase 2
8. GROUNDED in empirical patterns (not theoretical frameworks)

OUTPUT FORMAT:
{{
  "formulaciones": [
    {{
      "enfoque": "Name of organizing approach (e.g., 'Empirical configurations', 'Research dimensions', 'Impact patterns')",
      "justificacion": "Why this organization best reflects the data and is generalizable",
      "objetivo_general": "Complete text of general objective",
      "objetivos_especificos": [
        {{
          "texto": "Complete text of specific objective",
          "campos_clave": ["column1", "column2"],
          "n_estudios_soporte": "Approximate number",
          "tipo_analisis": "descriptive/comparative/relational/evaluative",
          "productos_esperados": ["Table X", "Figure Y", "Synthesis Z"]
        }}
      ],
      "cobertura_estimada": "% of studies covered by these objectives",
      "ventajas": ["Advantage 1", "Advantage 2"],
      "limitaciones": ["Limitation 1", "Limitation 2"],
      "generalizabilidad": "Would this structure work for reviews with more/fewer studies?"
    }}
  ],
  "recomendacion_final": "Which formulation you recommend and why, considering methodological rigor and generalizability"
}}
"""

        try:
            print("🎯 Generating objective proposals...")
            respuesta = self._llamar_llm(prompt, max_tokens=12000)
            self.objetivos_propuestos = self._extraer_categorias_json(respuesta)

            self._log_operacion('fase3_completa_inductivo', {
                'n_formulaciones': len(self.objetivos_propuestos.get('formulaciones', []))
            })

            print("✅ PHASE 3 COMPLETED (Data-Driven)")
            self._print_resumen_fase3()
            self._guardar_checkpoint('fase3_final_inductive')

            return self.objetivos_propuestos

        except Exception as e:
            print(f"✗ Error in Phase 3: {e}")
            return None

    # ============================================================================
    # UTILITIES
    # ============================================================================

    def _preparar_sintesis_fase1(self) -> str:
        """Prepare condensed text of Phase 1 results."""
        sintesis = []

        for columna, resultado in self.resultados_fase1.items():
            if 'sintesis' in resultado and 'taxonomia_final' in resultado['sintesis']:
                taxonomia = resultado['sintesis']['taxonomia_final']
                batch_info = resultado.get('batch_size_usado', 'N/A')
                sintesis.append(f"\n## {columna} (batch_size={batch_info}):")
                sintesis.append(json.dumps(taxonomia, indent=2, ensure_ascii=False)[:2000])

        return "\n".join(sintesis)

    def _preparar_contexto_fase3(self) -> str:
        """Prepare condensed context for objective generation."""
        contexto = []

        # Analytical axes from Phase 2
        if 'ejes_analiticos_emergentes' in self.resultados_fase2:
            contexto.append("EMERGENT ANALYTICAL AXES:")
            for eje in self.resultados_fase2['ejes_analiticos_emergentes']:
                contexto.append(f"- {eje.get('eje', '')}: {eje.get('justificacion', '')}")
                contexto.append(f"  Coverage: {eje.get('cobertura_estimada', 'N/A')}")

        # Key relationships from Phase 2
        if 'relaciones_clave' in self.resultados_fase2:
            contexto.append("\nKEY RELATIONSHIPS IDENTIFIED:")
            for rel in self.resultados_fase2['relaciones_clave'][:5]:
                contexto.append(f"- {rel.get('descripcion', '')} (robustness: {rel.get('robustez', 'N/A')})")

        # Recurring configurations from Phase 2
        if 'configuraciones_recurrentes' in self.resultados_fase2:
            contexto.append("\nRECURRING CONFIGURATIONS:")
            for config in self.resultados_fase2['configuraciones_recurrentes'][:3]:
                contexto.append(f"- {config.get('descripcion', '')}")

        # Dominant patterns from Phase 1
        contexto.append("\nDOMINANT PATTERNS BY DIMENSION:")
        for columna, resultado in self.resultados_fase1.items():
            if 'sintesis' in resultado and 'patron_dominante' in resultado['sintesis']:
                patron = resultado['sintesis']['patron_dominante']
                contexto.append(f"- {columna}: {patron}")

        return "\n".join(contexto)[:8000]

    def _llamar_llm(self, prompt: str, max_tokens: int = None) -> str:
        """Call language model with error handling."""
        max_tokens = max_tokens or self.TOKENS_RESPUESTA_MAX

        # Detect if model is a reasoning model (gpt-5, o1, o3, o4, etc.)
        is_reasoning_model = any([
            self.MODELO.startswith('gpt-5'),
            self.MODELO.startswith('o3'),
            self.MODELO.startswith('o4'),
            self.MODELO.startswith('o1'),
            self.MODELO.startswith('o2'),
            'reasoning' in self.MODELO.lower()
        ])

        try:
            # Build parameters dynamically
            api_params = {
                "model": self.MODELO,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are an expert in INDUCTIVE qualitative analysis of systematic reviews. You respond in structured JSON format. Your analysis must be completely DATA-DRIVEN without imposing predefined frameworks or assumptions."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            }

            # Reasoning models don't support temperature
            if not is_reasoning_model:
                api_params["temperature"] = self.TEMPERATURA

            # Use correct token parameter based on model
            if is_reasoning_model:
                api_params["max_completion_tokens"] = max_tokens
            else:
                api_params["max_tokens"] = max_tokens

            response = self.client.chat.completions.create(**api_params)

            return response.choices[0].message.content

        except Exception as e:
            raise Exception(f"Error calling {self.PROVEEDOR_LLM}: {str(e)}")

    def _extraer_categorias_json(self, respuesta: str) -> Dict:
        """Extract JSON from language model response."""
        try:
            # Try extracting JSON from markdown code blocks
            if "```json" in respuesta:
                inicio = respuesta.find("```json") + 7
                fin = respuesta.find("```", inicio)
                json_text = respuesta[inicio:fin].strip()
            elif "```" in respuesta:
                inicio = respuesta.find("```") + 3
                fin = respuesta.find("```", inicio)
                json_text = respuesta[inicio:fin].strip()
            else:
                json_text = respuesta.strip()

            return json.loads(json_text)

        except json.JSONDecodeError:
            return {'respuesta_texto': respuesta}

    def _log_operacion(self, tipo: str, datos: Dict):
        """Log operation."""
        self.log_data['operations'].append({
            'timestamp': datetime.now().isoformat(),
            'tipo': tipo,
            'datos': datos
        })

    def _guardar_checkpoint(self, fase: str):
        """Save results checkpoint."""
        checkpoint = {
            'fase': fase,
            'timestamp': datetime.now().isoformat(),
            'batch_size_usado': self.batch_size_optimo,
            'approach': 'inductive_unbiased',
            'fase1': self.resultados_fase1 if fase >= 'fase1' else None,
            'fase2': self.resultados_fase2 if fase >= 'fase2' else None,
            'fase3': self.objetivos_propuestos if fase == 'fase3_final' else None
        }

        filename = f"checkpoint_{fase}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(checkpoint, f, indent=2, ensure_ascii=False)

        print(f"\n💾 Checkpoint saved: {filename}")

    def guardar_resultados_completos(self, output_path: str = None):
        """Save all results and log."""
        if output_path is None:
            output_path = f"resultados_inductivos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

        resultados = {
            'metadata': self.log_data['metadata'],
            'configuracion': {
                'batch_size_optimo': self.batch_size_optimo,
                'tokens_por_registro': self.tokens_por_registro_promedio,
                'approach': 'inductive_unbiased',
                'columnas_analizadas': list(self.resultados_fase1.keys()),
                'justificacion': f"Purely inductive analysis - themes emerged from data without predefined categories"
            },
            'fase1_mapeo_dimensional_inductivo': self.resultados_fase1,
            'fase2_analisis_transversal_inductivo': self.resultados_fase2,
            'fase3_objetivos_data_driven': self.objetivos_propuestos,
            'log_operaciones': self.log_data['operations']
        }

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(resultados, f, indent=2, ensure_ascii=False)

        print(f"\n✅ Complete results saved: {output_path}")

        # Also save separate log
        with open(self.log_file, 'w', encoding='utf-8') as f:
            json.dump(self.log_data, f, indent=2, ensure_ascii=False)

        print(f"✅ Operation log: {self.log_file}")

    def _print_resumen_fase1(self):
        """Print Phase 1 summary."""
        print("\n📊 PHASE 1 SUMMARY:")
        print(f"   Batch size used: {self.batch_size_optimo} (consistent across columns)")
        print(f"   Approach: INDUCTIVE (unbiased)")

        for columna, resultado in self.resultados_fase1.items():
            n_validos = resultado.get('n_validos', 0)
            n_lotes = resultado.get('n_lotes', 0)

            if 'sintesis' in resultado and 'estadisticas' in resultado['sintesis']:
                stats = resultado['sintesis']['estadisticas']
                n_cats = stats.get('total_categorias_principales', 'N/A')
            else:
                n_cats = "N/A"

            print(f"   • {columna}:")
            print(f"      - Records: {n_validos} | Batches: {n_lotes} | Emergent Categories: {n_cats}")

    def _print_resumen_fase2(self):
        """Print Phase 2 summary."""
        print("\n📊 PHASE 2 SUMMARY:")

        if 'relaciones_clave' in self.resultados_fase2:
            print(f"   • Relationships identified: {len(self.resultados_fase2['relaciones_clave'])}")

        if 'ejes_analiticos_emergentes' in self.resultados_fase2:
            print(f"   • Emergent analytical axes: {len(self.resultados_fase2['ejes_analiticos_emergentes'])}")
            for eje in self.resultados_fase2['ejes_analiticos_emergentes']:
                print(f"      - {eje.get('eje', '')} (coverage: {eje.get('cobertura_estimada', 'N/A')})")

    def _print_resumen_fase3(self):
        """Print Phase 3 summary."""
        print("\n📊 PHASE 3 SUMMARY:")

        if 'formulaciones' in self.objetivos_propuestos:
            print(f"   • Formulations generated: {len(self.objetivos_propuestos['formulaciones'])}")

            for i, form in enumerate(self.objetivos_propuestos['formulaciones'], 1):
                print(f"\n   FORMULATION {i}: {form.get('enfoque', '')}")
                print(f"      GO: {form.get('objetivo_general', '')[:80]}...")
                print(f"      SOs: {len(form.get('objetivos_especificos', []))} objectives")
                print(f"      Coverage: {form.get('cobertura_estimada', 'N/A')}")
                print(f"      Generalizable: {form.get('generalizabilidad', 'N/A')[:60]}...")


# ============================================================================
# MAIN EXECUTION FUNCTION
# ============================================================================

def ejecutar_analisis_inductivo(data_path: str,
                                 columns_file: str = None,
                                 proveedor: str = None,
                                 modelo: str = None,
                                 interactive: bool = True,
                                 cache_dir: str = ".cache_analysis",
                                 use_cache: bool = True,
                                 min_valid_ratio: float = 0.3,
                                 max_not_mentioned_ratio: float = 0.7,
                                 exclude_columns: List[str] = None):
    """
    Execute complete inductive 3-phase analysis (PRISMA 2020 compliant).

    Args:
        data_path: Path to CSV/Excel file
        columns_file: Path to columnas.txt (optional)
        proveedor: LLM provider (None = auto-detect)
        modelo: Specific model (None = use recommended)
        interactive: If True, asks for confirmation between phases
        cache_dir: Directory for cache files
        use_cache: If True, uses cached results when available
        min_valid_ratio: Minimum valid data ratio (default 0.3 = 30%)
        max_not_mentioned_ratio: Maximum "not mentioned" ratio (default 0.7 = 70%)
        exclude_columns: Additional columns to exclude

    Returns:
        InductiveSystematicReviewAnalyzer with results
    """
    print("="*80)
    print("INDUCTIVE SYSTEMATIC REVIEW ANALYSIS")
    print("Unbiased Thematic Discovery - Version 3.2 (Smart Column Filtering)")
    print("="*80)
    print(f"Data file: {data_path}")
    if columns_file:
        print(f"Columns file: {columns_file}")
    print(f"Cache: {'ENABLED' if use_cache else 'DISABLED'}")
    print(f"Quality filters:")
    print(f"  • Min valid data: {min_valid_ratio*100:.0f}%")
    print(f"  • Max 'not mentioned': {max_not_mentioned_ratio*100:.0f}%")
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*80)

    # Initialize analyzer
    analyzer = InductiveSystematicReviewAnalyzer(
        data_path,
        columns_file,
        proveedor,
        modelo,
        min_valid_ratio=min_valid_ratio,
        cache_dir=cache_dir,
        exclude_columns=exclude_columns,
        max_not_mentioned_ratio=max_not_mentioned_ratio
    )

    # Show cached progress if exists
    if use_cache:
        progress = analyzer.list_cached_progress()
        if progress['completed_columns'] or progress['partial_batches']:
            print("\n♻️  RESUMING FROM CACHED PROGRESS:")
            if progress['completed_columns']:
                print(f"   ✓ {len(progress['completed_columns'])} columns already completed")
            if progress['partial_batches']:
                print(f"   ⏳ {len(progress['partial_batches'])} columns with partial progress")
            print()

    # Phase 1
    if interactive:
        input("\n▶️  Press ENTER to start PHASE 1 (Inductive Dimensional Mapping)...")
    analyzer.fase1_mapeo_dimensional_inductivo(calcular_automatico=True)

    # Phase 2
    if interactive:
        input("\n▶️  Press ENTER to start PHASE 2 (Inductive Cross-Dimensional Analysis)...")
    analyzer.fase2_analisis_transversal_inductivo()

    # Phase 3
    if interactive:
        input("\n▶️  Press ENTER to start PHASE 3 (Data-Driven Objective Construction)...")
    analyzer.fase3_construccion_objetivos_inductivo()

    # Save everything
    analyzer.guardar_resultados_completos()

    print("\n" + "="*80)
    print("✅ INDUCTIVE ANALYSIS COMPLETED")
    print("="*80)
    print("\nGenerated files:")
    print("   • resultados_inductivos_[timestamp].json")
    print("   • analisis_inductive_log_[timestamp].json")
    print("   • checkpoint_fase[X]_inductive_[timestamp].json (per phase)")
    print(f"\nBatch size used: {analyzer.batch_size_optimo} (dynamic)")
    print(f"Total studies: {len(analyzer.df)}")
    print(f"Valid columns analyzed: {len(analyzer.columnas_validas)}")
    print(f"Methodology: INDUCTIVE - themes emerged from data")

    return analyzer


# ============================================================================
# CLI INTERFACE
# ============================================================================

def crear_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser."""
    parser = argparse.ArgumentParser(
        description="Inductive Systematic Review Analyzer - Unbiased Thematic Discovery",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
EXAMPLES:

  1. Basic usage (auto-detect provider):
     python analisis_v3_inductive.py baseInfo.csv columnas.txt

  2. Specify DeepSeek R1 (direct):
     python analisis_v3_inductive.py baseInfo.csv columnas.txt --provider deepseek

  3. Use Kimi (MoonshotAI):
     python analisis_v3_inductive.py baseInfo.csv columnas.txt --provider kimi

  4. Use OpenRouter with Kimi K2 Thinking:
     python analisis_v3_inductive.py baseInfo.csv columnas.txt --provider openrouter --model moonshotai/kimi-k2-thinking

  5. Use OpenRouter with Qwen models:
     python analisis_v3_inductive.py baseInfo.csv columnas.txt --provider openrouter --model qwen/qwq-32b-preview

  6. Use OpenAI o1-preview:
     python analisis_v3_inductive.py baseInfo.csv columnas.txt --provider openai --model o1-preview

  7. Non-interactive mode:
     python analisis_v3_inductive.py baseInfo.csv columnas.txt --no-interactive

  8. Auto-discover columns (no columnas.txt):
     python analisis_v3_inductive.py baseInfo.csv
        """
    )

    parser.add_argument('data_file', help='Path to CSV/Excel with systematic review data')
    parser.add_argument('columns_file', nargs='?', default=None,
                       help='Path to columnas.txt (optional, auto-discovers if omitted)')

    parser.add_argument('--provider', '-p', choices=['deepseek', 'kimi', 'openrouter', 'openai'],
                       help='LLM provider (auto-detects if not specified)')
    parser.add_argument('--model', '-m', help='Specific model to use')
    parser.add_argument('--no-interactive', action='store_true',
                       help='Non-interactive mode (no confirmations)')
    parser.add_argument('--min-valid-ratio', type=float, default=0.3,
                       help='Minimum valid data ratio for columns (default: 0.3 = 30%%)')
    parser.add_argument('--max-not-mentioned', type=float, default=0.7,
                       help='Maximum "not mentioned" ratio allowed (default: 0.7 = 70%%)')
    parser.add_argument('--output', '-o', help='Output file path')
    parser.add_argument('--no-cache', action='store_true',
                       help='Disable incremental caching (start fresh)')
    parser.add_argument('--clear-cache', action='store_true',
                       help='Clear all cached results and start fresh')
    parser.add_argument('--show-cache', action='store_true',
                       help='Show cached progress and exit')
    parser.add_argument('--cache-dir', default='.cache_analysis',
                       help='Directory for cache files (default: .cache_analysis)')

    return parser


if __name__ == "__main__":
    parser = crear_parser()
    args = parser.parse_args()

    try:
        # Handle --show-cache
        if args.show_cache:
            from pathlib import Path
            cache_dir = Path(args.cache_dir)
            if not cache_dir.exists():
                print(f"❌ Cache directory does not exist: {cache_dir.absolute()}")
                sys.exit(0)

            print("="*80)
            print("CACHED PROGRESS")
            print("="*80)

            # Create temporary analyzer just to check cache
            temp_analyzer = InductiveSystematicReviewAnalyzer(
                args.data_file,
                args.columns_file,
                cache_dir=args.cache_dir
            )
            progress = temp_analyzer.list_cached_progress()

            print(f"\n📂 Cache directory: {progress['cache_dir']}")
            print(f"\n✅ Completed columns: {len(progress['completed_columns'])}")
            for col_info in progress['completed_columns']:
                print(f"   • {col_info['columna']} ({col_info['timestamp']})")

            if progress['partial_batches']:
                print(f"\n⏳ Partial analyses:")
                for col, n_batches in progress['partial_batches'].items():
                    print(f"   • {col}: {n_batches} batches cached")
            else:
                print(f"\n⏳ No partial analyses")

            sys.exit(0)

        # Handle --clear-cache
        if args.clear_cache:
            from pathlib import Path
            import shutil
            cache_dir = Path(args.cache_dir)
            if cache_dir.exists():
                shutil.rmtree(cache_dir)
                print(f"✓ Cache cleared: {cache_dir.absolute()}")
            else:
                print(f"⚠️  Cache directory does not exist: {cache_dir.absolute()}")
            sys.exit(0)

        # Normal execution
        analyzer = ejecutar_analisis_inductivo(
            args.data_file,
            args.columns_file,
            args.provider,
            args.model,
            interactive=not args.no_interactive,
            cache_dir=args.cache_dir,
            use_cache=not args.no_cache,
            min_valid_ratio=args.min_valid_ratio,
            max_not_mentioned_ratio=args.max_not_mentioned
        )

        if args.output:
            analyzer.guardar_resultados_completos(args.output)

    except KeyboardInterrupt:
        print("\n\n⚠️  Analysis interrupted by user")
        print("💾 Progress has been saved incrementally.")
        print("   Re-run the same command to continue from where you left off.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error during analysis: {e}")
        print("💾 Partial progress may have been saved.")
        print("   Use --show-cache to check saved progress")
        print("   Use --clear-cache to start fresh")
        import traceback
        traceback.print_exc()
        sys.exit(1)
