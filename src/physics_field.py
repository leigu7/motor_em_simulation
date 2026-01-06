from typing import Literal, Type, Dict, Any, Union
from abc import ABC, abstractmethod

class PhysicsField(ABC):
    """核心物理场基类，定义电磁分析的通用接口"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description

    @abstractmethod
    def get_equation(self) -> str:
        """返回该物理场的控制方程（如麦克斯韦方程）"""
        pass

    @abstractmethod
    def validate_params(self) -> bool:
        """验证物理场参数的有效性"""
        pass

    def __str__(self) -> str:
        return f"{self.name} ({self.description})"

class StaticMagnetic(PhysicsField):
    """静磁分析：忽略位移电流的稳态磁场模型（适用于低频电机）"""
    
    def __init__(self, ignore_displacement_current: bool = True):
        super().__init__(
            name="StaticMagnetic",
            description="稳态磁场分析（忽略位移电流）"
        )
        self.ignore_displacement_current = ignore_displacement_current

    def get_equation(self) -> str:
        return "∇ × (1/μ)∇A = J   (忽略位移电流 ∂D/∂t = 0)"

    def validate_params(self) -> bool:
        if not self.ignore_displacement_current:
            raise ValueError("StaticMagnetic requires ignore_displacement_current=True")
        return True

class TransientEddyCurrent(PhysicsField):
    """瞬态涡流分析：含时间依赖的磁场与涡流效应（适用于高频电机）"""
    
    def __init__(self, time_step: float, frequency: float):
        super().__init__(
            name="TransientEddyCurrent",
            description="瞬态涡流分析（含时间依赖）"
        )
        self.time_step = time_step
        self.frequency = frequency

    def get_equation(self) -> str:
        return "∇ × (σ∇A + ∂A/∂t) = -∇ × J   (含涡流项)"

    def validate_params(self) -> bool:
        if self.time_step <= 0:
            raise ValueError("time_step must be > 0")
        if self.frequency <= 0:
            raise ValueError("frequency must be > 0")
        return True

class LossCalculation(PhysicsField):
    """损耗计算基类，包含铁损和铜损"""
    
    def __init__(self, loss_type: Literal["IronLoss", "CopperLoss"]):
        super().__init__(
            name=loss_type,
            description=f"{loss_type} calculation"
        )
        self.loss_type = loss_type

    @abstractmethod
    def calculate(self, **kwargs) -> float:
        """计算损耗值（单位：W）"""
        pass

class IronLoss(LossCalculation):
    """铁损计算：包含磁滞损耗和涡流损耗"""
    
    def __init__(self, hysteresis_model: str = "JilesAtherton", frequency: float = 50.0):
        super().__init__("IronLoss")
        self.hysteresis_model = hysteresis_model
        self.frequency = frequency

    def calculate(self, flux_density: float, temperature: float = 25.0) -> float:
        """计算铁损（W/m³）"""
        return 0.5 * self.frequency * flux_density**2 * (1 + temperature/273)

    def validate_params(self) -> bool:
        if self.hysteresis_model not in ["JilesAtherton", "Bertotti"]:
            raise ValueError("hysteresis_model must be 'JilesAtherton' or 'Bertotti'")
        if self.frequency <= 0:
            raise ValueError("frequency must be > 0")
        return True

class CopperLoss(LossCalculation):
    """铜损计算：绕组电阻损耗"""
    
    def __init__(self, current_rms: float, resistance: float):
        super().__init__("CopperLoss")
        self.current_rms = current_rms
        self.resistance = resistance

    def calculate(self, **kwargs) -> float:
        """计算铜损（W）"""
        return self.current_rms**2 * self.resistance

    def validate_params(self) -> bool:
        if self.current_rms <= 0:
            raise ValueError("current_rms must be > 0")
        if self.resistance <= 0:
            raise ValueError("resistance must be > 0")
        return True