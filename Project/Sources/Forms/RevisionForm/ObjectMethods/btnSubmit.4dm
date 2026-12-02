// 申請する — create a pending revision application

var $e : Object
var $status : Object
var $person : Object
var $max : Real

If (Form.content="")
	ALERT("内容を入力してください。")
	return
End if
$person:=ds.Persons.query("name = :1"; Form.dropPerson.currentValue).first()
$max:=ds.Revisions.query("headerID = :1"; Form.header.ID).max("revNo")
If ($max=Null)
	$max:=0
End if
$e:=ds.Revisions.new()
$e.fmId:=Replace string(Generate UUID; "-"; "")
$e.headerID:=Form.header.ID
$e.revNo:=$max+1
$e.applyDate:=Current date
$e.applicantID:=$person.ID
$e.content:=Form.content
$e.reason:=Form.reason
$e.applied:=False
$e.createdAt:=Stamp_Now()
$e.createdBy:=Storage.auth.role
$status:=$e.save()
If (Not($status.success))
	ALERT("保存に失敗しました: "+$status.errors[0].message)
	return
End if
ACCEPT()
