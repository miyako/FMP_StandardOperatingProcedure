// 項目削除 — delete the selected step row and renumber

var $status : Object
var $e : Object
var $i : Integer

If (Form.selectedDetail=Null)
	ALERT("作業項目を選択してください。")
	return
End if
CONFIRM("No."+String(Form.selectedDetail.seqNo)+" を削除しますか？")
If (Not(OK=1))
	return
End if
$status:=Form.selectedDetail.delete()
If (Not($status.success))
	ALERT("削除に失敗しました: "+$status.errors[0].message)
	return
End if
$i:=1
For each ($e; Form.header.details.orderBy("seqNo asc"))
	$e.seqNo:=$i
	$e.save()
	$i:=$i+1
End for each
Form.selectedDetail:=Null
Form.details:=Form.header.details.orderBy("seqNo asc")
