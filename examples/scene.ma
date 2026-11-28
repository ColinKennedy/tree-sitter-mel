//Maya ASCII 2024 scene
//Name: scene.ma
//Codeset: 1252
requires maya "2024";
currentUnit -l centimeter -a degree -t film;
fileInfo "application" "maya";
fileInfo "product" "Maya 2024";
createNode transform -n "pCube1";
	rename -uid "440B60F6-4043-BB88-2DB6-198254337F8D";
	setAttr ".t" -type "double3" 1.5 0 -2e-3 ;
createNode mesh -n "pCubeShape1" -p "pCube1";
	setAttr -k off ".v";
	setAttr -s 4 ".vt[0:3]"  -0.5 -0.5 0.5 0.5 -0.5 0.5 -0.5 0.5 0.5 0.5 0.5 0.5;
connectAttr "pCubeShape1.iog" ":initialShadingGroup.dsm" -na;
// End of scene
