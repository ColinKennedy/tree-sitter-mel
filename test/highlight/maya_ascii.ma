//Maya ASCII 2016 scene
//^ comment
requires maya "2016";
// <- function.call
//            ^ string
createNode transform -n "pCube1";
// <- function.call
//                   ^ attribute
//                      ^ string
setAttr ".t" -type "double3" 0 0 0 ;
//      ^ string
//           ^ attribute
//                           ^ number
