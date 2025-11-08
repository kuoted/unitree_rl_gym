cmake_minimum_required(VERSION 3.8.3)
project(hrs_description)

# 查找依赖
find_package(ament_cmake REQUIRED)

  # 安装文件
foreach(dir config launch meshes rviz textures urdf)
  install(
    DIRECTORY ${dir}
    DESTINATION share/${PROJECT_NAME}
  )
endforeach(dir)

ament_export_dependencies(${THIS_PACKAGE_INCLUDE_DEPENDS})

ament_package()