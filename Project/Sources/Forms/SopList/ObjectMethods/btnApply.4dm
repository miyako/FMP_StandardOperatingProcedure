// 申請 — apply for a revision of the selected SOP

If (Form.selected=Null)
	ALERT("作業標準書を選択してください。")
	return
End if
OpenWindow("RevisionForm"; "改訂申請"; New object("header"; Form.selected); True)
SopList_applyFilter()
