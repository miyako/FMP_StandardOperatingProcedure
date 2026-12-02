// 保存

var $status : Object

Form.settings.appName:=Form.appName
If (Form.settings.fmId="")
	Form.settings.fmId:=Replace string(Generate UUID; "-"; "")
End if
If (Form.settings.createdAt="")
	Form.settings.createdAt:=Stamp_Now()
	Form.settings.createdBy:=Storage.auth.role
End if
Form.settings.modifiedAt:=Stamp_Now()
Form.settings.modifiedBy:=Storage.auth.role
$status:=Form.settings.save()
If (Not($status.success))
	ALERT("保存に失敗しました: "+$status.errors[0].message)
	return
End if
ALERT("保存しました。")
