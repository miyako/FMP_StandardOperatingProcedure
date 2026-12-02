#!/usr/bin/env python3
"""Generates Resources/sampleData.json from the fmp2json dump of 作業標準書管理.fmp12.

Rules (4dfmp12 skill):
- PUA characters (U+E000-U+F8FF) are stripped from every text value.
- Dates 'YYYY/MM/DD' become ISO 'YYYY-MM-DD'; missing dates become null.
- B|... flag columns ('1'/'0') become booleans.
- Numeric id columns become integers; FileMaker id columns are kept verbatim
  as text in fmNo/fmRef columns (provenance).
- Foreign keys are resolved to the port's longint IDs here, so SeedData.4dm
  only has to fromCollection each table.
- 'sourceCounts' records the dump's row counts for the seed test to assert.
"""
import json
import re
import sys

PUA = re.compile(r"[\ue000-\uf8ff]")

def clean(v):
    if isinstance(v, str):
        return PUA.sub("", v)
    return v

def date_iso(v):
    v = clean(v)
    if not v:
        return None
    m = re.match(r"^(\d{4})/(\d{2})/(\d{2})$", v)
    if not m:
        raise ValueError(f"unexpected date {v!r}")
    return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"

def num(v):
    v = clean(v)
    return int(v) if v not in (None, "") else None

def flag(v):
    return clean(v) == "1"

dump = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "/tmp/fmp0121.json"))
tables = {t["name"].split("|", 1)[1]: t for t in dump}
sourceCounts = {name: len(t["values"]) for name, t in tables.items() if t["values"]}

def rows(name):
    return [{k: clean(v) for k, v in r.items()} for r in tables[name]["values"]]

def prov(r):
    """The four audit columns every FileMaker table carries (text, verbatim)."""
    return {
        "createdAt": r.get("作成情報タイムスタンプ") or "",
        "createdBy": r.get("作成者") or "",
        "modifiedAt": r.get("修正情報タイムスタンプ") or "",
        "modifiedBy": r.get("修正者") or "",
    }

# --- parents -------------------------------------------------------------
appSettings = [{
    "fmId": r["主キー"],
    "appName": r.get("アプリ名") or "",
    "logoRef": r.get("ロゴ") or "",
**prov(r)
} for r in rows("設定")]

categoryL = [{
    "fmId": r["主キー"],
    "code": r["分類大ID"],
    "name": r["分類大"],
**prov(r)
} for r in rows("分類大")]

categoryM = [{
    "fmId": r["主キー"],
    "lCode": r["分類大ID"],
    "code": r["分類中ID"],
    "name": r["分類中"],
**prov(r)
} for r in rows("分類中")]

categoryS = [{
    "fmId": r["主キー"],
    "lCode": r["分類大ID"],
    "mCode": r["分類中ID"],
    "code": r["分類小ID"],
    "name": r["分類小"],
**prov(r)
} for r in rows("分類小")]

persons = [{
    "fmId": r["主キー"],
    "code": r["担当者ID"],
    "name": r["担当者"],
    "seqNo": num(r.get("No")),
**prov(r)
} for r in rows("担当者")]

qualifications = [{
    "fmId": r["主キー"],
    "code": r["資格ID"],
    "name": r["資格名"],
**prov(r)
} for r in rows("資格")]

# --- resolve id maps ------------------------------------------------------
personIdByCode = {p["code"]: i + 1 for i, p in enumerate(persons)}
qualIdByCode = {q["code"]: i + 1 for i, q in enumerate(qualifications)}
headerIdByFmNo = {}  # filled after headers

sopHeaders = []
for i, r in enumerate(rows("標準書H"), start=1):
    headerIdByFmNo[r["標準書HID"]] = i
    sopHeaders.append({
        "fmId": r["主キー"],
        "fmNo": r["標準書HID"],
        "lCode": r["分類大ID"],
        "mCode": r["分類中ID"],
        "sCode": r["分類小ID"],
        "seqNo": num(r.get("No")),
        "docNo": r["文書番号"],
        "title": r["作業標準書名"],
        "createdDate": date_iso(r.get("作成日")),
        "approvedDate": date_iso(r.get("承認日")),
        "authorID": personIdByCode[r.get("作成者ID")],
        "approverID": personIdByCode.get(r.get("承認者ID"), 0),
        "inUse": flag(r.get("B|使用中")),
        **prov(r),
    })

sopDetails = [{
    "fmId": r["主キー"],
    "fmNo": r["標準書DID"],
    "headerID": headerIdByFmNo[r["標準書HID"]],
    "seqNo": num(r.get("No")),
    "workItem": r.get("作業項目") or "",
    "step": r.get("作業手順") or "",
    "criticalPoint": r.get("急所") or "",
    "notes": r.get("備考") or "",
    "inUse": flag(r.get("B|使用中")),
    "objState1": r.get("OBJ1") or "",
    "objState2": r.get("OBJ2") or "",
    "objState3": r.get("OBJ3") or "",
    "objState4": r.get("OBJ4") or "",
**prov(r)
} for r in rows("標準書D")]

revisions = [{
    "fmId": r["主キー"],
    "headerID": headerIdByFmNo[r["標準書HID"]],
    "revNo": num(r.get("改訂番号")),
    "applyDate": date_iso(r.get("申請日")),
    "applicantID": personIdByCode[r["申請者ID"]],
    "content": r.get("内容") or "",
    "reason": r.get("理由") or "",
    "revisedDate": date_iso(r.get("改訂日")),
    "reviserID": personIdByCode.get(r.get("改訂者ID"), 0),
    "applied": flag(r.get("B|改訂")),
**prov(r)
} for r in rows("申請改訂")]

requiredQualifications = [{
    "fmId": r["主キー"],
    "headerID": headerIdByFmNo[r["標準書HID"]],
    "qualificationID": qualIdByCode[r["資格ID"]],
**prov(r)
} for r in rows("必要資格")]

data = {
    "$comment": "Sample data generated from the original 作業標準書管理.fmp12 dump "
                "(scripts/gen_sample_data.py); ids are the port's autosequence values, "
                "fmId/fmNo/fmCode columns keep the original FileMaker identifiers.",
    "sourceCounts": sourceCounts,
    "appSettings": appSettings,
    "categoryL": categoryL,
    "categoryM": categoryM,
    "categoryS": categoryS,
    "persons": persons,
    "qualifications": qualifications,
    "sopHeaders": sopHeaders,
    "sopDetails": sopDetails,
    "revisions": revisions,
    "requiredQualifications": requiredQualifications,
}

out = sys.argv[2] if len(sys.argv) > 2 else "Resources/sampleData.json"
with open(out, "w") as f:
    json.dump(data, f, ensure_ascii=False, indent="\t")
    f.write("\n")
print("wrote", out)
for k, v in sourceCounts.items():
    print(f"  {k}: {v} rows")
