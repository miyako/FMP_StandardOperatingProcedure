// 承認 — approve the selected pending revision application (administrator only)

var $status : Object

If (Form.selected=Null)
	ALERT("申請を選択してください。")
	return
End if
If (Form.selected.applied)
	ALERT("この申請は既に改訂済です。")
	return
End if
CONFIRM("改訂 "+String(Form.selected.revNo)+" を承認しますか？")
If (Not(OK=1))
	return
End if
Form.selected.revisedDate:=Current date
Form.selected.reviserID:=0  // approved by the admin account (no 担当者 record)
Form.selected.modifiedAt:=Stamp_Now()
Form.selected.modifiedBy:=Storage.auth.role
$status:=Form.selected.save()
If (Not($status.success))
	ALERT("保存に失敗しました: "+$status.errors[0].message)
	return
End if
Form.revisions:=ds.Revisions.query("headerID = :1"; Form.header.ID).orderBy("revNo asc")
