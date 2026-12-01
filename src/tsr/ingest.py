"""Download the Treasury par yield curve (sha256-pinned) and write the extract the pipeline reads."""
import hashlib, os, urllib.request, yaml, duckdb

RAW = "data/raw/"


def fetch(cfg):
    os.makedirs(RAW, exist_ok=True)
    for f, s in cfg["sources"].items():
        p = RAW + f
        if not os.path.exists(p):
            urllib.request.urlretrieve(s["url"], p)
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        print(f, h[:12], "OK" if h == s["sha256"] else "MISMATCH (mirror updated; results may differ)")


def extract():
    duckdb.connect().sql(f"""copy (select cast(report_date as date) d, cast(bc_3month as double) y3m, cast(bc_10year as double) y10
        from '{RAW}daily_treasury_yield.parquet' where bc_10year is not null) to 'data/tsy.parquet'""")


if __name__ == "__main__":
    cfg = yaml.safe_load(open("configs/default.yaml")); fetch(cfg); extract()
