// compileTest — scratch method (not committed): whole-project compile
MESSAGES OFF
var $r : Object
$r:=Compile project({targets: ["arm64_macOS_lib"]})
File("/RESOURCES/tests/compile.json").setText(JSON Stringify($r; *))
QUIT 4D
