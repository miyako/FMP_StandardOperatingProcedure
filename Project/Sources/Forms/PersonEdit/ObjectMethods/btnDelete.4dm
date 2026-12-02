// 削除 — headers/revisions referencing this person keep their ID (0 = blank)

var $status : Object
var $h : Object
var $r : Object

If (Form.selected=Null)
	ALERT("担当者を選択してください。")
	return
End if
CONFIRM("担当者 "+Form.selected.name+" を削除しますか？\n参照する作業標準書・改訂履歴の名前は空欄になります。")
If (Not(OK=1))
	return
End if
For each ($h; ds.SopHeaders.query("authorID = :1"; Form.selected.ID))
	$h.authorID:=0
	$h.save()
End for each
For each ($h; ds.SopHeaders.query("approverID = :1"; Form.selected.ID))
	$h.approverID:=0
	$h.save()
End for each
For each ($r; ds.Revisions.query("applicantID = :1"; Form.selected.ID))
	$r.applicantID:=0
	$r.save()
End for each
For each ($r; ds.Revisions.query("reviserID = :1"; Form.selected.ID))
	$r.reviserID:=0
	$r.save()
End for each
$status:=Form.selected.delete()
If (Not($status.success))
	ALERT("削除に失敗しました: "+$status.errors[0].message)
	return
End if
Form.selected:=Null
Form.persons:=ds.Persons.all().orderBy("seqNo asc")
