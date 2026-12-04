// 項目追加 — append a new step row to this SOP

var $e : Object
var $status : Object
var $max : Real

If (Form.header=Null)
	ALERT("先に作業標準書を保存してください。")
	return
End if
If (Form.details=Null)
	Form.details:=Form.header.details.orderBy("seqNo asc")
End if
$e:=ds.SopDetails.new()
$e.fmId:=Replace string(Generate UUID; "-"; "")
$e.headerID:=Form.header.ID
$max:=Form.details.max("seqNo")
If ($max=Null)
	$max:=0
End if
$e.seqNo:=$max+1
$e.workItem:="新規作業項目"
$e.step:=""
$e.criticalPoint:=""
$e.notes:=""
$e.inUse:=True
$status:=$e.save()
If (Not($status.success))
	ALERT("追加に失敗しました: "+$status.errors[0].message)
	return
End if
Form.details:=Form.header.details.orderBy("seqNo asc")
