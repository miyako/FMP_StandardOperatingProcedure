// No並替 — toggle the No sort direction

If (Form.sortDesc=True)
	Form.sops:=Form.sops.orderBy("seqNo asc")
	Form.sortDesc:=False
Else
	Form.sops:=Form.sops.orderBy("seqNo desc")
	Form.sortDesc:=True
End if
