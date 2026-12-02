// 削除 — delete the selected SOP and its children (administrator only)

var $status : Object

If (Form.selected=Null)
	ALERT("作業標準書を選択してください。")
	return
End if
CONFIRM(Form.selected.docNo+" "+Form.selected.title+" を削除しますか？")
If (Not(OK=1))
	return
End if
ds.SopDetails.query("headerID = :1"; Form.selected.ID).delete()
ds.Revisions.query("headerID = :1"; Form.selected.ID).delete()
ds.RequiredQualifications.query("headerID = :1"; Form.selected.ID).delete()
$status:=Form.selected.delete()
If (Not($status.success))
	ALERT("削除に失敗しました: "+$status.errors[0].message)
	return
End if
Form.selected:=Null
SopList_applyFilter()
