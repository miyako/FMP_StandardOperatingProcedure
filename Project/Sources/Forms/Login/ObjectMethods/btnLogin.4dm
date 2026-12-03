// ログイン — validate the account against the original sample credentials

var $ok : Boolean

$ok:=CheckLogin(Form.account; Form.password)
If ($ok)
	// ログインダイアログを OK=1 で閉じる。Menu ハブは起動メソッド（Start）
	// が DIALOG の返りを見て開く。ここで開くと、親ダイアログの終了時に
	// 非モーダル Dialog も破棄され、CANCEL/ACCEPT の対象も不定になる。
	ACCEPT()
Else
	ALERT("アカウントまたはパスワードが正しくありません。")
End if
