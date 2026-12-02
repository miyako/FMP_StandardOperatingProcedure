// ログイン — validate the account against the original sample credentials

var $ok : Boolean

$ok:=CheckLogin(Form.account; Form.password)
If ($ok)
	OpenWindow("Menu"; "作業標準書管理"; New object("role"; Storage.auth.role); False)
	ACCEPT()
Else
	ALERT("アカウントまたはパスワードが正しくありません。")
End if
