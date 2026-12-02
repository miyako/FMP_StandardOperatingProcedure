// 中分類 削除 — cascades to its 小 rows

var $status : Object

If (Form.selM=Null)
	ALERT("中分類を選択してください。")
	return
End if
CONFIRM("中分類 "+Form.selM.name+" とその小分類を削除しますか？")
If (Not(OK=1))
	return
End if
ds.CategoryS.query("lCode = :1 and mCode = :2"; Form.selM.lCode; Form.selM.code).delete()
$status:=Form.selM.delete()
If (Not($status.success))
	ALERT("削除に失敗しました: "+$status.errors[0].message)
	return
End if
Form.selM:=Null
Form.mList:=ds.CategoryM.all().orderBy("lCode asc, code asc")
Form.sList:=ds.CategoryS.all().orderBy("lCode asc, mCode asc, code asc")
