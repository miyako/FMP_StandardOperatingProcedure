// 明細 — open the selected SOP

If (Form.selected=Null)
	ALERT("作業標準書を選択してください。")
	return
End if
OpenWindow("SopDetail"; Form.selected.docNo+" "+Form.selected.title; New object("header"; Form.selected); True)
SopList_applyFilter()
