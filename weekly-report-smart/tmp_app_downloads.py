"""TEMPORARY (delete after use): app downloads of OLJ and OT by day, hour and source, from GA4. Read-only."""
import json, os, datetime as dt
import pandas as pd
from google.oauth2 import service_account
from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import (RunReportRequest, DateRange, Dimension, Metric, FilterExpression,
                                                Filter, FilterExpressionList)
PROP = "properties/328439412"
creds = service_account.Credentials.from_service_account_info(json.loads(os.environ["GA4_SA_KEY"]),
                                                              scopes=["https://www.googleapis.com/auth/analytics.readonly"])
client = BetaAnalyticsDataClient(credentials=creds)
sf = lambda **k: FilterExpression(filter=Filter(field_name="streamName", string_filter=Filter.StringFilter(case_sensitive=False, **k)))
OLJ = sf(match_type=Filter.StringFilter.MatchType.CONTAINS, value="olj")
OT = FilterExpression(or_group=FilterExpressionList(expressions=[sf(match_type=Filter.StringFilter.MatchType.BEGINS_WITH, value="OT"),
                                                                 sf(match_type=Filter.StringFilter.MatchType.CONTAINS, value="orient today")]))
def ev(*names):
    return FilterExpression(filter=Filter(field_name="eventName", in_list_filter=Filter.InListFilter(values=list(names))))
def both(a, b): return FilterExpression(and_group=FilterExpressionList(expressions=[a, b]))
def q(dims, mets, flt, start, end):
    rows, off = [], 0
    while True:
        r = client.run_report(RunReportRequest(property=PROP, date_ranges=[DateRange(start_date=start, end_date=end)],
                                               dimensions=[Dimension(name=d) for d in dims], metrics=[Metric(name=m) for m in mets],
                                               dimension_filter=flt, limit=100000, offset=off))
        rows += [[v.value for v in x.dimension_values] + [float(v.value) for v in x.metric_values] for x in r.rows]
        off += len(r.rows)
        if not r.rows or off >= r.row_count: break
    return pd.DataFrame(rows, columns=dims + mets)
END = dt.date.fromisoformat(os.environ.get("REPORT_WEEK_END") or "2026-12-20")
THIS = (END - dt.timedelta(days=6)).isoformat(); LAST = (END - dt.timedelta(days=13)).isoformat()
OUT = "tmp_app_downloads"; os.makedirs(OUT, exist_ok=True)
meta = client.get_metadata(name=f"{PROP}/metadata")
print("property time zone dims available:", [d.api_name for d in meta.dimensions if d.api_name in ("dateHour", "firstUserSource", "appVersion", "newVsReturning")])
for brand, flt in (("OLJ", OLJ), ("OT", OT)):
    E = both(flt, ev("app_download", "first_open", "app_remove", "app_update"))
    D = both(flt, ev("app_download"))
    q(["date", "streamName", "eventName"], ["eventCount", "totalUsers"], E, (END - dt.timedelta(weeks=12, days=6)).isoformat(), END.isoformat()).to_csv(f"{OUT}/{brand}_daily.csv", index=False)
    q(["dateHour", "streamName", "eventName"], ["eventCount"], E, LAST, END.isoformat()).to_csv(f"{OUT}/{brand}_hourly.csv", index=False)
    for name, dims in {"country": ["country"], "source": ["firstUserSource", "firstUserMedium", "firstUserCampaignName"],
                       "version": ["appVersion"], "newret": ["newVsReturning"], "device": ["deviceModel"], "osver": ["operatingSystemVersion"],
                       "city": ["city"]}.items():
        parts = []
        for lab, s in (("this", THIS), ("last", LAST)):
            e = END.isoformat() if lab == "this" else (END - dt.timedelta(days=7)).isoformat()
            try:
                x = q(["streamName"] + dims, ["eventCount", "totalUsers"], D, s, e); x["week"] = lab; parts.append(x)
            except Exception as err:
                print(f"{brand} {name}: {str(err)[:150]}")
        if parts: pd.concat(parts).to_csv(f"{OUT}/{brand}_by_{name}.csv", index=False)
    print(brand, "done")
import shutil; shutil.make_archive("tmp_app_downloads", "zip", OUT); print("zip ok")
