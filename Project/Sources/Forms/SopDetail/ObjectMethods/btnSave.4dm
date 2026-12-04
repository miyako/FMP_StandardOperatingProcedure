// 保存 — save the header and any edited detail rows

var $status : Object
var $e : Object

If (Form.header.fmId="")
	Form.header.fmId:=Replace string(Generate UUID; "-"; "")
End if
If (Form.header.createdAt="")
	Form.header.createdAt:=Stamp_Now()
	Form.header.createdBy:=Storage.auth.role
End if
Form.header.modifiedAt:=Stamp_Now()
Form.header.modifiedBy:=Storage.auth.role
If (Form.details=Null)
	Form.details:=Form.header.details.orderBy("seqNo asc")
End if
$status:=Form.header.save()
If (Not($status.success))
	ALERT("保存に失敗しました: "+$status.errors[0].message)
	return
End if
For each ($e; Form.details)
	$status:=$e.save()
	If (Not($status.success))
		ALERT("明細の保存に失敗しました: "+$status.errors[0].message)
		return
	End if
End for each
Form.details:=Form.header.details.orderBy("seqNo asc")
