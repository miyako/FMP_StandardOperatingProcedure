// Seeds the database from Resources/sampleData.json, which was generated from
// the original 作業標準書管理.fmp12 dump (fmp2json; see scripts/gen_sample_data.py
// and Documentation/Port-mapping.md). Foreign keys are already resolved to the
// port's longint IDs by the generator; the original FileMaker identifiers are
// kept verbatim in each table's fmId / fmNo / fmCode columns (provenance).
// Runs only when the database is empty.

#DECLARE($silent : Boolean)

var $data : Object
var $file : 4D.File

If (ds.Persons.all().length>0)
	If (Not($silent))
		ALERT("サンプルデータは既に登録されています。")
	End if
	return
End if

$file:=File("/RESOURCES/sampleData.json")
If (Not($file.exists))
	If (Not($silent))
		ALERT("sampleData.json が見つかりません。")
	End if
	return
End if

$data:=JSON Parse($file.getText())

// parents first (no foreign keys), then children; order matters because
// RequiredQualifications and the revision rows reference SopHeaders.ID
ds.AppSettings.fromCollection($data.appSettings)
ds.CategoryL.fromCollection($data.categoryL)
ds.CategoryM.fromCollection($data.categoryM)
ds.CategoryS.fromCollection($data.categoryS)
ds.Persons.fromCollection($data.persons)
ds.Qualifications.fromCollection($data.qualifications)
ds.SopHeaders.fromCollection($data.sopHeaders)
ds.SopDetails.fromCollection($data.sopDetails)
ds.Revisions.fromCollection($data.revisions)
ds.RequiredQualifications.fromCollection($data.requiredQualifications)
