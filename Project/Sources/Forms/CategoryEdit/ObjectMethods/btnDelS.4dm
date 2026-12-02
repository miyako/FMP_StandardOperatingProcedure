// 小分類 削除

var $status : Object

If (Form.selS=Null)
	ALERT("小分類を選択してください。")
	return
End if
CONFIRM("小分類 "+Form.selS.name+" を削除しますか？")
If (Not(OK=1))
	return
End if
$status:=Form.selS.delete()
If (Not($status.success))
	ALERT("削除に失敗しました: "+$status.errors[0].message)
	return
End if
Form.selS:=Null
Form.sList:=ds.CategoryS.all().orderBy("lCode asc, mCode asc, code asc")
