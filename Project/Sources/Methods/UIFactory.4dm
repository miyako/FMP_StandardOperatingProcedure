//%attributes = {"invisible":true}
// Form-data factory for dialog_screenshot_with_data (UI captures).
// Seeds the sample data on first use and returns the form data each
// captured form needs; the forms' own On Load fills in the rest.

#DECLARE($formName : Text) -> $form : Object

If (ds.Persons.all().length=0)
	SeedData(True)
End if

// captures run as the administrator so every button is enabled
Use (Storage)
	Storage.auth:=New shared object("role"; "admin")
End use

$form:=New object()

Case of
	: ($formName="Login")
		// let the capture chain's accept exercise the real login path
		$form.account:="admin"
		$form.password:="admin"
	: ($formName="SopDetail") | ($formName="RevisionList") | ($formName="RevisionForm")
		$form.header:=ds.SopHeaders.query("docNo = :1"; "23-001").first()
	: ($formName="Settings")
		$form.settings:=ds.AppSettings.all().first()
End case
