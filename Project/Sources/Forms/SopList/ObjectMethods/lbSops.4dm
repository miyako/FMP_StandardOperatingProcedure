// list box: double click opens the SOP detail

If (FORM Event.code=On Double Clicked)
	If (Form.selected#Null)
		OpenWindow("SopDetail"; Form.selected.docNo+" "+Form.selected.title; New object("header"; Form.selected); True)
		SopList_applyFilter()
	End if
End if
