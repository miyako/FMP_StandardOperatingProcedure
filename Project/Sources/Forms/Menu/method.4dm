// Menu — form method

If (FORM Event.code=On Load)
	// master-editing and settings are administrator-only, as in the original
	If (Not(IsAdmin()))
		OBJECT SET ENABLED(*; "btnCategory"; False)
		OBJECT SET ENABLED(*; "btnQualification"; False)
		OBJECT SET ENABLED(*; "btnPerson"; False)
		OBJECT SET ENABLED(*; "btnSettings"; False)
	End if
End if
