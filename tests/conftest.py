import sys
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

BIST_VAR = (KOK / "data" / "raw" / "xu100.csv").exists()
FRAUD_VAR = (KOK / "data" / "raw" / "creditcard.csv").exists()
bist_gerekli = pytest.mark.skipif(not BIST_VAR, reason="data/raw/xu100.csv yok (python src/veri_indir.py bist)")
fraud_gerekli = pytest.mark.skipif(not FRAUD_VAR, reason="data/raw/creditcard.csv yok (bkz. data/README.md)")
