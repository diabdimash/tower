import io, csv
import pandas as pd

def sniff_delimiter(sample: bytes) -> str:
    try:
        sn = csv.Sniffer().sniff(sample.decode('utf-8', 'ignore'))
        return sn.delimiter
    except Exception:
        return ','

def read_csv_fast(
    b: bytes,
    delim: str = ',',
    enc: str = 'utf-8',
    header=0,
    skip_rows: int = 0,
):
    """
    Fast CSV read with graceful fallback:
      - tries pyarrow engine first (fast)
      - on ParserError/EngineError falls back to pandas 'python' engine
    """
    kwargs = dict(
        sep=delim,
        encoding=enc,
        header=header,
        skiprows=int(skip_rows) if skip_rows else None,
    )
    # Try Arrow (fast) then fall back
    try:
        return pd.read_csv(io.BytesIO(b), engine='pyarrow', **kwargs)
    except Exception:
        return pd.read_csv(io.BytesIO(b), engine='python', **kwargs)
