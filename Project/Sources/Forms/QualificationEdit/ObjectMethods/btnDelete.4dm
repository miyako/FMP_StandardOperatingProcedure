// 削除 — also drops the 必要資格 rows that reference it

var $status : Object

If (Form.selected=Null)
	ALERT("資格を選択してください。")
	return
End if
CONFIRM("資格 "+Form.selected.name+" を削除しますか？")
If (Not(OK=1))
	return
End if
ds.RequiredQualifications.query("qualificationID = :1"; Form.selected.ID).delete()
$status:=Form.selected.delete()
If (Not($status.success))
	ALERT("削除に失敗しました: "+$status.errors[0].message)
	return
End if
Form.selected:=Null
Form.quals:=ds.Qualifications.all().orderBy("code asc")
