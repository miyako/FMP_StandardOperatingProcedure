// 保存 — save every edited category row

var $status : Object
var $e : Object

For each ($e; Form.lList)
	$status:=CategoryEntity_save($e; Storage.auth.role)
	If (Not($status.success))
		ALERT("保存に失敗しました: "+$status.errors[0].message)
		return
	End if
End for each
For each ($e; Form.mList)
	$status:=CategoryEntity_save($e; Storage.auth.role)
	If (Not($status.success))
		ALERT("保存に失敗しました: "+$status.errors[0].message)
		return
	End if
End for each
For each ($e; Form.sList)
	$status:=CategoryEntity_save($e; Storage.auth.role)
	If (Not($status.success))
		ALERT("保存に失敗しました: "+$status.errors[0].message)
		return
	End if
End for each
ALERT("保存しました。")
