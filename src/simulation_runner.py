from typing import Dict, Any
from src.parameters import ParameterSpec, GeometryParams, MaterialParams, ExcitationParams
from src.physics_field import StaticMagnetic, TransientEddyCurrent, IronLoss, CopperLoss

class SimulationRunner:
    def __init__(self, parameter_spec: ParameterSpec):
        self.parameter_spec = parameter_spec
        self.physics_field = None

    def set_physics_field(self, physics_field: str):
        """设置物理场类型"""
        if physics_field == "StaticMagnetic":
            self.physics_field = StaticMagnetic()
        elif physics_field == "TransientEddyCurrent":
            self.physics_field = TransientEddyCurrent(time_step=0.001, frequency=50.0)
        else:
            raise ValueError(f"Unsupported physics field: {physics_field}")

    def run_simulation(self, input_params: Dict[str, Any]) -> Dict[str, Any]:
        """运行仿真并返回结果"""
        # 验证输入
        self.parameter_spec.validate_input(input_params)
        
        # 1. 处理几何参数
        geometry = GeometryParams(**input_params)
        # 2. 处理材料参数
        material = MaterialParams(**input_params)
        # 3. 处理激励参数
        excitation = ExcitationParams(**input_params)
        
        # 4. 根据物理场类型运行
        if self.physics_field is None:
            raise RuntimeError("Physics field not set")
        
        # 模拟计算（实际中会调用物理模型）
        result = {
            "air_gap_flux_density": 1.2,  # T
            "cogging_torque": 0.5,        # Nm
            "iron_loss": 150.0,           # W
            "copper_loss": 20.0           # W
        }
        
        # 验证输出
        self.parameter_spec.validate_output(result)
        return result