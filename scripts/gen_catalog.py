#!/usr/bin/env python3
"""Generates Project/Sources/catalog.4DCatalog for the FMP_StandardOperatingProcedure port.

Deterministic UUID scheme (4dcatalog skill):
  table  A{tt}000000000000000000000000000000
  field  F{tt}{ff}0000000000000000000000000000
  index  C{tt}{ff}0000000000000000000000000000
  rel    D{nn}000000000000000000000000000000
Field comments carry the original FileMaker field names (provenance).
"""
import re
import sys

def T(n): return f"A{n:03d}{'0'*28}"
def F(t, f): return f"F{t:03d}{f:04d}{'0'*24}"
def C(t, f): return f"C{t:03d}{f:04d}{'0'*24}"
def R(n): return f"D{n:03d}{'0'*28}"

# (table_id, name, fm_name, [(field_id, name, type, attrs, comment)])
TABLES = [
    (1, "AppSettings", "設定", [
        (1, "ID", 4, 'unique="true" autosequence="true" not_null="true"', "主キー"),        (3, "createdAt", 10, 'limiting_length="255"', "作成情報タイムスタンプ (text, provenance)"),
        (4, "createdBy", 10, 'limiting_length="255"', "作成者 (text, provenance)"),
        (5, "modifiedAt", 10, 'limiting_length="255"', "修正情報タイムスタンプ (text, provenance)"),
        (6, "modifiedBy", 10, 'limiting_length="255"', "修正者 (text, provenance)"),
        (2, "fmId", 10, 'limiting_length="255"', "主キー (original FileMaker UUID, provenance)"),
        (3, "appName", 14, '', "アプリ名"),
        (4, "logoRef", 10, 'limiting_length="255"', "ロゴ (container reference token; picture not exported by fmptools)"),
    ]),
    (2, "CategoryL", "分類大", [
        (1, "ID", 4, 'unique="true" autosequence="true" not_null="true"', "主キー"),        (3, "createdAt", 10, 'limiting_length="255"', "作成情報タイムスタンプ (text, provenance)"),
        (4, "createdBy", 10, 'limiting_length="255"', "作成者 (text, provenance)"),
        (5, "modifiedAt", 10, 'limiting_length="255"', "修正情報タイムスタンプ (text, provenance)"),
        (6, "modifiedBy", 10, 'limiting_length="255"', "修正者 (text, provenance)"),
        (2, "fmId", 10, 'limiting_length="255"', "主キー (original FileMaker UUID, provenance)"),
        (3, "code", 10, 'limiting_length="255"', "分類大ID"),
        (4, "name", 14, '', "分類大"),
    ]),
    (3, "CategoryM", "分類中", [
        (1, "ID", 4, 'unique="true" autosequence="true" not_null="true"', "主キー"),        (3, "createdAt", 10, 'limiting_length="255"', "作成情報タイムスタンプ (text, provenance)"),
        (4, "createdBy", 10, 'limiting_length="255"', "作成者 (text, provenance)"),
        (5, "modifiedAt", 10, 'limiting_length="255"', "修正情報タイムスタンプ (text, provenance)"),
        (6, "modifiedBy", 10, 'limiting_length="255"', "修正者 (text, provenance)"),
        (2, "fmId", 10, 'limiting_length="255"', "主キー (original FileMaker UUID, provenance)"),
        (3, "lCode", 10, 'limiting_length="255"', "分類大ID"),
        (4, "code", 10, 'limiting_length="255"', "分類中ID"),
        (5, "name", 14, '', "分類中"),
    ]),
    (4, "CategoryS", "分類小", [
        (1, "ID", 4, 'unique="true" autosequence="true" not_null="true"', "主キー"),        (3, "createdAt", 10, 'limiting_length="255"', "作成情報タイムスタンプ (text, provenance)"),
        (4, "createdBy", 10, 'limiting_length="255"', "作成者 (text, provenance)"),
        (5, "modifiedAt", 10, 'limiting_length="255"', "修正情報タイムスタンプ (text, provenance)"),
        (6, "modifiedBy", 10, 'limiting_length="255"', "修正者 (text, provenance)"),
        (2, "fmId", 10, 'limiting_length="255"', "主キー (original FileMaker UUID, provenance)"),
        (3, "lCode", 10, 'limiting_length="255"', "分類大ID"),
        (4, "mCode", 10, 'limiting_length="255"', "分類中ID"),
        (5, "code", 10, 'limiting_length="255"', "分類小ID"),
        (6, "name", 14, '', "分類小"),
    ]),
    (5, "Persons", "担当者", [
        (1, "ID", 4, 'unique="true" autosequence="true" not_null="true"', "主キー"),        (3, "createdAt", 10, 'limiting_length="255"', "作成情報タイムスタンプ (text, provenance)"),
        (4, "createdBy", 10, 'limiting_length="255"', "作成者 (text, provenance)"),
        (5, "modifiedAt", 10, 'limiting_length="255"', "修正情報タイムスタンプ (text, provenance)"),
        (6, "modifiedBy", 10, 'limiting_length="255"', "修正者 (text, provenance)"),
        (2, "fmId", 10, 'limiting_length="255"', "主キー (original FileMaker UUID, provenance)"),
        (3, "code", 10, 'limiting_length="255"', "担当者ID"),
        (4, "name", 14, '', "担当者"),
        (5, "seqNo", 4, '', "No"),
    ]),
    (6, "Qualifications", "資格", [
        (1, "ID", 4, 'unique="true" autosequence="true" not_null="true"', "主キー"),        (3, "createdAt", 10, 'limiting_length="255"', "作成情報タイムスタンプ (text, provenance)"),
        (4, "createdBy", 10, 'limiting_length="255"', "作成者 (text, provenance)"),
        (5, "modifiedAt", 10, 'limiting_length="255"', "修正情報タイムスタンプ (text, provenance)"),
        (6, "modifiedBy", 10, 'limiting_length="255"', "修正者 (text, provenance)"),
        (2, "fmId", 10, 'limiting_length="255"', "主キー (original FileMaker UUID, provenance)"),
        (3, "code", 10, 'limiting_length="255"', "資格ID"),
        (4, "name", 14, '', "資格名"),
    ]),
    (7, "SopHeaders", "標準書H", [
        (1, "ID", 4, 'unique="true" autosequence="true" not_null="true"', "主キー"),        (3, "createdAt", 10, 'limiting_length="255"', "作成情報タイムスタンプ (text, provenance)"),
        (4, "createdBy", 10, 'limiting_length="255"', "作成者 (text, provenance)"),
        (5, "modifiedAt", 10, 'limiting_length="255"', "修正情報タイムスタンプ (text, provenance)"),
        (6, "modifiedBy", 10, 'limiting_length="255"', "修正者 (text, provenance)"),
        (2, "fmId", 10, 'limiting_length="255"', "主キー (original FileMaker UUID, provenance)"),
        (3, "lCode", 10, 'limiting_length="255"', "分類大ID"),
        (4, "mCode", 10, 'limiting_length="255"', "分類中ID"),
        (5, "sCode", 10, 'limiting_length="255"', "分類小ID"),
        (6, "fmNo", 10, 'limiting_length="255"', "標準書HID (original FileMaker header id, provenance)"),
        (7, "seqNo", 4, '', "No"),
        (8, "docNo", 10, 'limiting_length="255"', "文書番号"),
        (9, "title", 14, '', "作業標準書名"),
        (10, "createdDate", 8, '', "作成日"),
        (11, "approvedDate", 8, '', "承認日 (empty while unapproved)"),
        (12, "authorID", 4, '', "作成者ID -> Persons.ID"),
        (13, "approverID", 4, '', "承認者ID -> Persons.ID (0 while unapproved)"),
        (14, "inUse", 1, '', "B|使用中"),
    ]),
    (8, "SopDetails", "標準書D", [
        (1, "ID", 4, 'unique="true" autosequence="true" not_null="true"', "主キー"),        (3, "createdAt", 10, 'limiting_length="255"', "作成情報タイムスタンプ (text, provenance)"),
        (4, "createdBy", 10, 'limiting_length="255"', "作成者 (text, provenance)"),
        (5, "modifiedAt", 10, 'limiting_length="255"', "修正情報タイムスタンプ (text, provenance)"),
        (6, "modifiedBy", 10, 'limiting_length="255"', "修正者 (text, provenance)"),
        (2, "fmId", 10, 'limiting_length="255"', "主キー (original FileMaker UUID, provenance)"),
        (3, "headerID", 4, '', "標準書HID -> SopHeaders.ID"),
        (4, "fmNo", 10, 'limiting_length="255"', "標準書DID (original FileMaker detail id, provenance)"),
        (5, "seqNo", 4, '', "No"),
        (6, "workItem", 14, '', "作業項目"),
        (7, "step", 14, '', "作業手順"),
        (8, "criticalPoint", 14, '', "急所"),
        (9, "notes", 14, '', "備考"),
        (10, "inUse", 1, '', "B|使用中"),
        (11, "objState1", 10, 'limiting_length="255"', "OBJ1 (FileMaker UI state, kept verbatim minus PUA; unused in the port)"),
        (12, "objState2", 10, 'limiting_length="255"', "OBJ2 (FileMaker UI state)"),
        (13, "objState3", 10, 'limiting_length="255"', "OBJ3 (FileMaker UI state)"),
        (14, "objState4", 10, 'limiting_length="255"', "OBJ4 (FileMaker UI state)"),
    ]),
    (9, "Revisions", "申請改訂", [
        (1, "ID", 4, 'unique="true" autosequence="true" not_null="true"', "主キー"),        (3, "createdAt", 10, 'limiting_length="255"', "作成情報タイムスタンプ (text, provenance)"),
        (4, "createdBy", 10, 'limiting_length="255"', "作成者 (text, provenance)"),
        (5, "modifiedAt", 10, 'limiting_length="255"', "修正情報タイムスタンプ (text, provenance)"),
        (6, "modifiedBy", 10, 'limiting_length="255"', "修正者 (text, provenance)"),
        (2, "fmId", 10, 'limiting_length="255"', "主キー (original FileMaker UUID, provenance)"),
        (3, "headerID", 4, '', "標準書HID -> SopHeaders.ID"),
        (4, "revNo", 4, '', "改訂番号"),
        (5, "applyDate", 8, '', "申請日"),
        (6, "applicantID", 4, '', "申請者ID -> Persons.ID"),
        (7, "content", 14, '', "内容"),
        (8, "reason", 14, '', "理由"),
        (9, "revisedDate", 8, '', "改訂日 (empty while the application is pending)"),
        (10, "reviserID", 4, '', "改訂者ID -> Persons.ID (0 while pending)"),
        (11, "applied", 1, '', "B|改訂 (true = revision applied, false = application pending)"),
    ]),
    (10, "RequiredQualifications", "必要資格", [
        (1, "ID", 4, 'unique="true" autosequence="true" not_null="true"', "主キー"),        (3, "createdAt", 10, 'limiting_length="255"', "作成情報タイムスタンプ (text, provenance)"),
        (4, "createdBy", 10, 'limiting_length="255"', "作成者 (text, provenance)"),
        (5, "modifiedAt", 10, 'limiting_length="255"', "修正情報タイムスタンプ (text, provenance)"),
        (6, "modifiedBy", 10, 'limiting_length="255"', "修正者 (text, provenance)"),
        (2, "fmId", 10, 'limiting_length="255"', "主キー (original FileMaker UUID, provenance)"),
        (3, "headerID", 4, '', "標準書HID -> SopHeaders.ID"),
        (4, "qualificationID", 4, '', "資格ID -> Qualifications.ID"),
    ]),
]

# (rel_no, name_Nto1, name_1toN, src_table, src_field, dst_table, dst_field)
RELS = [
    (1, "header", "details", 8, 3, 7, 1),
    (2, "header", "revisions", 9, 3, 7, 1),
    (3, "header", "requiredQualifications", 10, 3, 7, 1),
    (4, "qualification", "requiredFor", 10, 4, 6, 1),
    (5, "author", "authoredHeaders", 7, 12, 5, 1),
    (6, "approver", "approvedHeaders", 7, 13, 5, 1),
    (7, "applicant", "appliedRevisions", 9, 6, 5, 1),
    (8, "reviser", "revisedRevisions", 9, 10, 5, 1),
]

def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')

out = []
out.append('<?xml version="1.0" encoding="UTF-8"?>')
out.append('<!DOCTYPE base SYSTEM "http://www.4d.com/dtd/2007/base.dtd" >')
out.append('<base name="FMP_StandardOperatingProcedure" uuid="B0000000000000000000000000000000" collation_locale="ja">')
out.append('\t<schema name="DEFAULT_SCHEMA"/>')
for tid, name, fm, fields in TABLES:
    out.append(f'\t<table name="{name}" uuid="{T(tid)}" id="{tid}">')
    for fid, fname, ftype, attrs, comment in fields:
        m = re.search(r'limiting_length="(\d+)"', attrs)
        extra = f' limiting_length="{m.group(1)}"' if m else ''
        line = f'\t\t<field name="{fname}" uuid="{F(tid, fid)}" type="{ftype}"{extra}'
        rest = attrs.replace('limiting_length="255"', '').strip()
        if rest:
            line += ' ' + ' '.join(rest.split())
        line += f' id="{fid}">'
        if comment:
            line += f'\n\t\t\t<field_extra>\n\t\t\t\t<comment format="text">{esc(comment)}</comment>\n\t\t\t</field_extra>'
        line += '\t\t</field>'
        out.append(line)
    pk = fields[0]
    out.append(f'\t\t<primary_key field_name="{pk[1]}" field_uuid="{F(tid, 1)}"/>')
    out.append('\t</table>')
for n, nto1, n1ton, st, sf, dt, df in RELS:
    sfield = next(f for f in TABLES[st-1][3] if f[0] == sf)
    dfield = next(f for f in TABLES[dt-1][3] if f[0] == df)
    out.append(f'\t<relation name_Nto1="{nto1}" name_1toN="{n1ton}" uuid="{R(n)}" auto_load_Nto1="false" auto_load_1toN="false" integrity="reject" state="1">')
    out.append(f'\t\t<related_field kind="source">')
    out.append(f'\t\t\t<field_ref uuid="{F(st, sf)}" name="{sfield[1]}">')
    out.append(f'\t\t\t\t<table_ref uuid="{T(st)}" name="{TABLES[st-1][1]}"/>')
    out.append(f'\t\t\t</field_ref>')
    out.append(f'\t\t</related_field>')
    out.append(f'\t\t<related_field kind="destination">')
    out.append(f'\t\t\t<field_ref uuid="{F(dt, df)}" name="{dfield[1]}">')
    out.append(f'\t\t\t\t<table_ref uuid="{T(dt)}" name="{TABLES[dt-1][1]}"/>')
    out.append(f'\t\t\t</field_ref>')
    out.append(f'\t\t</related_field>')
    out.append(f'\t</relation>')
# indexes: PK (type 1 unique) + FK (type 3)
for tid, name, fm, fields in TABLES:
    out.append(f'\t<index kind="regular" unique_keys="true" uuid="{C(tid, 1)}" type="1">')
    out.append(f'\t\t<field_ref uuid="{F(tid, 1)}" name="ID">')
    out.append(f'\t\t\t<table_ref uuid="{T(tid)}" name="{name}"/>')
    out.append(f'\t\t</field_ref>')
    out.append(f'\t</index>')
FKS = [(8, 3), (9, 3), (10, 3), (10, 4), (7, 12), (7, 13), (9, 6), (9, 10)]
for tid, fid in FKS:
    fname = next(f for f in TABLES[tid-1][3] if f[0] == fid)[1]
    out.append(f'\t<index kind="regular" unique_keys="false" uuid="{C(tid, fid)}" type="3">')
    out.append(f'\t\t<field_ref uuid="{F(tid, fid)}" name="{fname}">')
    out.append(f'\t\t\t<table_ref uuid="{T(tid)}" name="{TABLES[tid-1][1]}"/>')
    out.append(f'\t\t</field_ref>')
    out.append(f'\t</index>')
# keyword index on the SOP title for the name search
out.append(f'\t<index kind="keywords" unique_keys="false" uuid="{C(7, 9)}" type="7">')
out.append(f'\t\t<field_ref uuid="{F(7, 9)}" name="title">')
out.append(f'\t\t\t<table_ref uuid="{T(7)}" name="SopHeaders"/>')
out.append(f'\t\t</field_ref>')
out.append(f'\t</index>')
out.append('\t<base_extra>')
out.append('\t\t<journal_file journal_file_enabled="true"/>')
out.append('\t</base_extra>')
out.append('</base>')

path = sys.argv[1] if len(sys.argv) > 1 else 'Project/Sources/catalog.4DCatalog'
open(path, 'w').write('\n'.join(out) + '\n')
print(f"wrote {path}")
