include(CMakeFindDependencyMacro)
find_dependency(Gnuradio 3.10)
include("${CMAKE_CURRENT_LIST_DIR}/gnuradio-adaptivefskTargets.cmake")
