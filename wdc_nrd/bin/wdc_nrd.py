#!/usr/bin/env python3
"""Splunk scripted input: prints yesterday's newly registered domains (WHOIS Data Center) as JSON lines."""
import configparser, csv, datetime as dt, io, json, os, sys, urllib.parse, urllib.request, zipfile

_opener = urllib.request.build_opener()
_opener.addheaders = [("User-Agent", "wdc-splunk-app/0.1")]
urllib.request.install_opener(_opener)

API = "https://api.whoisdatacenter.com/v4/download/nrd"
FIELDS = ["domain_name", "create_date", "update_date", "expiry_date", "query_time",
          "domain_registrar_name", "registrant_country"]


def api_key():
    key = os.environ.get("WDC_API_KEY")
    if key:
        return key
    here = os.path.dirname(os.path.abspath(__file__))
    cfg = configparser.ConfigParser()
    cfg.read(os.path.join(here, "..", "local", "wdc.conf"))
    return cfg.get("api", "api_key", fallback="")


def main():
    key = api_key()
    if not key or key == "YOUR_API_KEY":
        sys.stderr.write("wdc_nrd: set api_key in local/wdc.conf\n")
        return 1
    day = (dt.datetime.now(dt.timezone.utc).date() - dt.timedelta(days=1)).isoformat()
    url = API + "?" + urllib.parse.urlencode({"apiKey": key, "date": day})
    with urllib.request.urlopen(url, timeout=180) as r:
        blob = r.read()
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        for name in z.namelist():
            with z.open(name) as f:
                for row in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8", errors="replace")):
                    print(json.dumps({k: row.get(k, "") for k in FIELDS}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
