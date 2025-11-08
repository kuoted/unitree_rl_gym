import mujoco
import mujoco.viewer  # 可视化工具

# 加载 URDF 文件（自动转换为 MJCF）
model = mujoco.MjModel.from_xml_path("meshes/humanoid5_mujoco.urdf")  # 替换为你的 URDF 路径
data = mujoco.MjData(model)

# 启动可视化窗口
with mujoco.viewer.launch_passive(model, data) as viewer:
    # 保持窗口打开（可交互：鼠标拖动旋转视角，滚轮缩放）
    while True:
        mujoco.mj_step(model, data)  # 模拟步进
        viewer.sync()  # 同步视图