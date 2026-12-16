"""SEC insider datasets 2006q1..2022q4: open-market SALES (code S) to a compact parquet. Resumable per quarter."""
import io
import sys
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab.data import _get, _log  # noqa: E402

OUT = ROOT / "data" / "panels" / "insider_sales_2006_2022.parquet"
CH = ROOT / "data" / "cache" / "insider_sales_q"; CH.mkdir(parents=True, exist_ok=True)
for y in range(2006, 2023):
    for q in range(1, 5):
        f = CH / f"{y}q{q}.parquet"
        if f.exists():
            continue
        url = f"https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/{y}q{q}_form345.zip"
        try:
            z = zipfile.ZipFile(io.BytesIO(_get(url).content))
        except Exception as e:
            print("fail", y, q, e, flush=True); continue
        sub = pd.read_csv(z.open("SUBMISSION.tsv"), sep="\t", dtype=str, usecols=["ACCESSION_NUMBER", "FILING_DATE", "DOCUMENT_TYPE", "ISSUERCIK", "ISSUERTRADINGSYMBOL"])
        tr = pd.read_csv(z.open("NONDERIV_TRANS.tsv"), sep="\t", dtype=str, usecols=["ACCESSION_NUMBER", "TRANS_DATE", "TRANS_CODE", "TRANS_SHARES", "TRANS_PRICEPERSHARE", "TRANS_ACQUIRED_DISP_CD"])
        own = pd.read_csv(z.open("REPORTINGOWNER.tsv"), sep="\t", dtype=str, usecols=["ACCESSION_NUMBER", "RPTOWNERCIK", "RPTOWNER_RELATIONSHIP"])
        tr = tr[(tr.TRANS_CODE == "S") & (tr.TRANS_ACQUIRED_DISP_CD == "D")]
        own = own.drop_duplicates("ACCESSION_NUMBER")
        d = tr.merge(sub[sub.DOCUMENT_TYPE.isin(["4", "4/A"])], on="ACCESSION_NUMBER").merge(own, on="ACCESSION_NUMBER", how="left")
        d["value"] = pd.to_numeric(d.TRANS_SHARES, errors="coerce") * pd.to_numeric(d.TRANS_PRICEPERSHARE, errors="coerce")
        d[["ACCESSION_NUMBER", "FILING_DATE", "TRANS_DATE", "ISSUERCIK", "ISSUERTRADINGSYMBOL", "RPTOWNERCIK", "RPTOWNER_RELATIONSHIP", "value"]].to_parquet(f)
        print(y, q, len(d), flush=True)
df = pd.concat([pd.read_parquet(f) for f in sorted(CH.glob("*.parquet"))], ignore_index=True)
df["FILING_DATE"] = pd.to_datetime(df.FILING_DATE, format="%d-%b-%Y", errors="coerce")
df.to_parquet(OUT, compression="zstd")
_log("sec", "insider datasets 2006q1-2022q4 (S only)", "https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/", len(df))
print(df.shape)
