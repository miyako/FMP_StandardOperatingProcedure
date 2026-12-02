// 履歴 — revision history of the selected SOP

If (Form.selected=Null)
	ALERT("作業標準書を選択してください。")
	return
End if
OpenWindow("RevisionList"; "改訂履歴"; New object("header"; Form.selected); True)
