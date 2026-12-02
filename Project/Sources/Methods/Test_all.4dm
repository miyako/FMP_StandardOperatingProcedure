// Headless test suite (tool4d --skip-onstartup --startup-method=Test_all).
// Seeds the sample data into a fresh data file, asserts the row counts
// against the sourceCounts recorded from the original FileMaker dump, and
// exercises the ported logic (login, entity classes, master helpers).
// Writes Resources/tests/test_result.json and prints PASS/FAIL; tool4d
// always exits 0, so gate on the marker, not the exit code.

var $results : Collection
var $failures : Collection
$results:=New collection()
$failures:=New collection()

// --- seed ---------------------------------------------------------------
var $seed : Object
$seed:=New object()
$seed.before:=ds.Persons.all().length
SeedData(True)
$seed.after:=ds.Persons.all().length
$results.push(New object("check"; "seed runs"; "before"; $seed.before; "after"; $seed.after))

// --- row counts vs the original FileMaker dump ---------------------------
var $expected : Object
$expected:=JSON Parse(File("/RESOURCES/sampleData.json").getText()).sourceCounts
var $counts : Object
$counts:={}
$counts["設定_AppSettings"]:=ds.AppSettings.all().length
$counts["分類大_CategoryL"]:=ds.CategoryL.all().length
$counts["分類中_CategoryM"]:=ds.CategoryM.all().length
$counts["分類小_CategoryS"]:=ds.CategoryS.all().length
$counts["標準書H_SopHeaders"]:=ds.SopHeaders.all().length
$counts["標準書D_SopDetails"]:=ds.SopDetails.all().length
$counts["申請改訂_Revisions"]:=ds.Revisions.all().length
$counts["資格_Qualifications"]:=ds.Qualifications.all().length
$counts["必要資格_RequiredQualifications"]:=ds.RequiredQualifications.all().length
$counts["担当者_Persons"]:=ds.Persons.all().length

var $k : Text
For each ($k; $counts)
	If ($counts[$k]=$expected[Split string($k; "_")[0]])
		$results.push(New object("check"; "count "+$k; "ok"; True))
	Else
		$failures.push(New object("check"; "count "+$k; "got"; $counts[$k]; "want"; $expected[Split string($k; "_")[0]]))
	End if
End for each

// --- relations resolved --------------------------------------------------
var $h : Object
$h:=ds.SopHeaders.query("docNo = :1"; "23-001").first()
If ($h=Null)
	$failures.push(New object("check"; "header 23-001 exists"; "ok"; False))
Else
	If ($h.author.name="担当 一郎")
		$results.push(New object("check"; "author relation"; "name"; $h.author.name))
	Else
		$failures.push(New object("check"; "author relation"; "got"; $h.author.name; "want"; "担当 一郎"))
	End if
	If ($h.details.length=3)
		$results.push(New object("check"; "details relation"; "count"; $h.details.length))
	Else
		$failures.push(New object("check"; "details relation"; "got"; $h.details.length; "want"; 3))
	End if
	// computed attribute from SopHeadersEntity
	$results.push(New object("check"; "appliedCount"; "value"; $h.appliedCount))
	// provenance kept verbatim
	If ($h.createdAt="2023/07/06 15:18")
		$results.push(New object("check"; "createdAt verbatim"; "ok"; True))
	Else
		$failures.push(New object("check"; "createdAt verbatim"; "got"; $h.createdAt))
	End if
End if

// --- entity classes ------------------------------------------------------
var $rev : Object
$rev:=ds.Revisions.query("applied = :1"; True).first()
If ($rev#Null)
	If ($rev.stateText="改訂済")
		$results.push(New object("check"; "stateText applied"; "ok"; True))
	Else
		$failures.push(New object("check"; "stateText applied"; "got"; $rev.stateText))
	End if
End if
$rev:=ds.Revisions.query("applied = :1"; False).first()
If ($rev#Null)
	If ($rev.stateText="申請中")
		$results.push(New object("check"; "stateText pending"; "ok"; True))
	Else
		$failures.push(New object("check"; "stateText pending"; "got"; $rev.stateText))
	End if
End if

// --- login / role --------------------------------------------------------
If (CheckLogin("admin"; "admin"))
	$results.push(New object("check"; "login admin"; "role"; Storage.auth.role))
	If (IsAdmin())
		$results.push(New object("check"; "IsAdmin true"; "ok"; True))
	Else
		$failures.push(New object("check"; "IsAdmin true"; "ok"; False))
	End if
Else
	$failures.push(New object("check"; "login admin"; "ok"; False))
End if

If (CheckLogin("user"; ""))
	If (Not(IsAdmin()))
		$results.push(New object("check"; "login user"; "role"; Storage.auth.role))
	Else
		$failures.push(New object("check"; "IsAdmin false for user"; "ok"; False))
	End if
Else
	$failures.push(New object("check"; "login user"; "ok"; False))
End if

If (Not(CheckLogin("wrong"; "creds")))
	$results.push(New object("check"; "login rejects wrong"; "ok"; True))
Else
	$failures.push(New object("check"; "login rejects wrong"; "ok"; False))
End if

// --- master helpers ------------------------------------------------------
If (CategoryEntity_maxCode(ds.CategoryS)=27)
	$results.push(New object("check"; "maxCode CategoryS"; "ok"; True))
Else
	$failures.push(New object("check"; "maxCode CategoryS"; "got"; CategoryEntity_maxCode(ds.CategoryS); "want"; 27))
End if

// CategoryEntity_save stamps and saves
var $p : Object
$p:=ds.Persons.new()
$p.name:="テスト太郎"
$p.code:=String(CategoryEntity_maxCode(ds.Persons)+1)
$p.seqNo:=99
var $st : Object
$st:=CategoryEntity_save($p; "tester")
If ($st.success)
	$p:=ds.Persons.query("name = :1"; "テスト太郎").first()
	If ($p.createdBy="tester")
		$results.push(New object("check"; "save stamps"; "ok"; True))
	Else
		$failures.push(New object("check"; "save stamps"; "got"; $p.createdBy))
	End if
	$p.drop()
Else
	$failures.push(New object("check"; "save success"; "status"; JSON Stringify($st)))
End if

// --- report --------------------------------------------------------------
var $report : Object
$report:=New object("pass"; $failures.length=0; "results"; $results; "failures"; $failures)
Folder("/RESOURCES/tests").create()
File("/RESOURCES/tests/test_result.json").setText(JSON Stringify($report; *))

If ($failures.length=0)
	LOG EVENT(1; "TESTS PASS ("+String($results.length)+" checks)")
Else
	LOG EVENT(1; "TESTS FAIL ("+String($failures.length)+" failures): "+JSON Stringify($failures))
End if
