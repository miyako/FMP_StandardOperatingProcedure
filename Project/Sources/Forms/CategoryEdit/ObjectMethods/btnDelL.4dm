// 大分類 削除 — cascades to its 中/小 rows

var $status : Object

If (Form.selL=Null)
	ALERT("大分類を選択してください。")
	return
End if
CONFIRM("大分類 "+Form.selL.name+" とその中/小分類を削除しますか？")
If (Not(OK=1))
	return
End if
ds.CategoryS.query("lCode = :1"; Form.selL.code).delete()
ds.CategoryM.query("lCode = :1"; Form.selL.code).delete()
$status:=Form.selL.delete()
If (Not($status.success))
	ALERT("削除に失敗しました: "+$status.errors[0].message)
	return
End if
Form.selL:=Null
Form.lList:=ds.CategoryL.all().orderBy("code asc")
Form.mList:=ds.CategoryM.all().orderBy("lCode asc, code asc")
Form.sList:=ds.CategoryS.all().orderBy("lCode asc, mCode asc, code asc")
