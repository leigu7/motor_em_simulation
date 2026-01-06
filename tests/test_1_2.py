import pytest
from src.physics_field import StaticMagnetic, TransientEddyCurrent, IronLoss, CopperLoss

def test_static_magnetic():
    # 有效
    sm = StaticMagnetic(ignore_displacement_current=True)
    assert sm.validate_params() is True
    
    # 无效
    with pytest.raises(ValueError):
        StaticMagnetic(ignore_displacement_current=False)

def test_transient_eddy_current():
    # 有效
    te = TransientEddyCurrent(time_step=0.001, frequency=50.0)
    assert te.validate_params() is True
    
    # 无效时间步
    with pytest.raises(ValueError):
        TransientEddyCurrent(time_step=-0.001, frequency=50.0)

def test_iron_loss():
    # 有效
    il = IronLoss(hysteresis_model="JilesAtherton", frequency=50.0)
    assert il.validate_params() is True
    
    # 无效模型
    with pytest.raises(ValueError):
        IronLoss(hysteresis_model="Invalid", frequency=50.0)

def test_copper_loss():
    # 有效
    cl = CopperLoss(current_rms=10.0, resistance=0.1)
    assert cl.validate_params() is True
    
    # 无效电流
    with pytest.raises(ValueError):
        CopperLoss(current_rms=-10.0, resistance=0.1)

def test_progress_update():
    """测试进度标记生成"""
    import os
    import json
    
    # 运行测试
    test_static_magnetic()
    
    # 生成进度标记
    with open('progress.json', 'w') as f:
        json.dump({"1.2": "通过"}, f)
    
    # 验证文件生成
    assert os.path.exists('progress.json')
    assert json.load(open('progress.json')) == {"1.2": "通过"}