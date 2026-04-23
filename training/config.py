"""
训练入口使用的配置桥接（`train.py` 等从此处 `import TrainingConfig`）。

不要在此文件里写两套任务的默认值；请从 *_example.py 复制出工作副本：

- 训狗：复制 dog_config_example.py → dog_config.py（去掉文件名中的 _example）。
- 训猫：复制 cat_config_example.py → cat_config.py。

导入顺序：优先加载 dog_config；若不存在则加载 cat_config。若两者都存在，将始终使用
dog_config。训猫时请确保不存在 dog_config.py，或暂时改名/移走。
"""

try:
    from dog_config import TrainingConfig
except ModuleNotFoundError:
    try:
        from cat_config import TrainingConfig
    except ModuleNotFoundError as err:
        raise ModuleNotFoundError(
            "未找到 dog_config 或 cat_config。请先复制其一：\n"
            "  copy dog_config_example.py dog_config.py\n"
            "  或 copy cat_config_example.py cat_config.py"
        ) from err
