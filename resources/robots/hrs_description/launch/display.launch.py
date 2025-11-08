from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, ExecuteProcess, GroupAction,
                            IncludeLaunchDescription, LogInfo)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import (
    Command, FindExecutable, LaunchConfiguration, PathJoinSubstitution)
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    # 声明启动参数
    gui_arg = DeclareLaunchArgument(
        name='gui',
        default_value='true',
        choices=['true', 'false'],
        description='Flag to enable joint_state_publisher_gui'
    )

    rviz_arg = DeclareLaunchArgument(
        name='rvizconfig',
        default_value='default.rviz',
        description='Path to rviz config file'
    )

    use_sim_time_arg = DeclareLaunchArgument(
        name='use_sim_time',
        default_value='false',
        choices=['true', 'false'],
        description='Use simulation (Gazebo) clock if true'
    )

    # 获取包路径
    pkg_share = FindPackageShare(
        package='hrs_description').find('hrs_description')
    default_rviz_config_path = PathJoinSubstitution(
        [pkg_share, 'config', LaunchConfiguration('rvizconfig')])

    # 动态生成URDF内容（从Xacro文件）
    # with open(default_rviz_config_path, 'r') as f:
    #     semantic_content = f.read()
    robot_description_content = Command([
        PathJoinSubstitution([FindExecutable(name='xacro')]),
        ' ',
        PathJoinSubstitution([pkg_share, 'urdf', 'hsswrobot5.urdf']),
        ' use_sim_time:=', LaunchConfiguration('use_sim_time')
    ])

    robot_description = {'robot_description': ParameterValue(robot_description_content, value_type=str)}

    # 启动joint_state_publisher节点
    # 启动joint_state_publisher节点
    joint_state_publisher_node = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        condition=IfCondition(LaunchConfiguration('gui'))
    )
    
    # 启动joint_state_publisher_gui节点（可选）
    joint_state_publisher_gui_node = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        condition=IfCondition(LaunchConfiguration('gui'))
    )

    # 启动robot_state_publisher节点
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[robot_description, {
            'use_sim_time': LaunchConfiguration('use_sim_time')}]
    )

    # 启动rviz2节点
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', default_rviz_config_path],
        parameters=[{'use_sim_time': LaunchConfiguration('use_sim_time')}]
    )

    # # 包含Gazebo启动文件（可选）
    # gazebo_launch = IncludeLaunchDescription(
    #     PythonLaunchDescriptionSource([
    #         PathJoinSubstitution(
    #             [FindPackageShare('gazebo_ros'), 'launch', 'gazebo.launch.py'])
    #     ]),
    #     launch_arguments={'verbose': 'true'}.items()
    # )

    # 生成Gazebo加载命令
    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-topic', 'robot_description', '-entity', 'my_robot'],
        output='screen',
        condition=IfCondition(LaunchConfiguration('use_sim_time'))
    )

    # 定义启动组
    robot_display_group = GroupAction([
        joint_state_publisher_node,
        joint_state_publisher_gui_node,
        robot_state_publisher_node,
        rviz_node
    ])

    # 创建LaunchDescription对象并添加所有动作
    ld = LaunchDescription()

    # 添加启动参数声明
    ld.add_action(gui_arg)
    ld.add_action(rviz_arg)
    ld.add_action(use_sim_time_arg)

    # 添加节点和启动文件包含
    ld.add_action(robot_display_group)
    # ld.add_action(gazebo_launch)
    # ld.add_action(spawn_entity)

    # 添加日志信息
    ld.add_action(
        LogInfo(msg="Launching my robot description with visualization..."))

    return ld