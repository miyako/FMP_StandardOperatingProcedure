// 設定 — form method

Case of
	: (FORM Event.code=On Load)
		Form.settings:=ds.AppSettings.all().first()
		If (Form.settings=Null)
			Form.settings:=ds.AppSettings.new()
		End if
		Form.appName:=Form.settings.appName
		Form.logoText:=Form.settings.logoRef
		If (Not(IsAdmin()))
			OBJECT SET ENTERABLE(*; "appNameInput"; False)
			OBJECT SET ENABLED(*; "btnSave"; False)
		End if
End case
