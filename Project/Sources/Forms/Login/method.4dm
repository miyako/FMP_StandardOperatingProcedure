// ログイン — form method

Case of
	: (FORM Event.code=On Load)
		// 空データ ({}) で開いたとき Form.account / Form.password は Null に
		// なる。Null のまま CheckLogin の Text パラメータに渡すと引数結合で
		// タイプエラーになるため、空文字列に初期化する。
		If (Form.account=Null)
			Form.account:=""
		End if
		If (Form.password=Null)
			Form.password:=""
		End if
End case
