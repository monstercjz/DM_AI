# HumanizedRandomizer 系统使用说明

## 核心理念

`HumanizedRandomizer` 旨在提供一个高度复杂且难以预测的人性化行为引擎。您无需再关心具体的延迟时间或行为模式，只需在您的业务流程中集成它，并告知它每次操作的结果即可。

系统的核心思想是**状态驱动**：
1.  在任务开始前，创建一个 `HumanizedRandomizer` 实例，代表一个具有独立“人格”的虚拟操作者。
2.  在每次操作后，通过调用 `.wait(success: bool)` 方法，将操作结果（成功或失败）反馈给系统。
3.  系统会根据收到的结果，动态更新其内部的生理/心理状态（如精力、疲劳、耐心、专注度），并自动执行一次符合当前状态的、高度随机化的等待。

## 使用步骤

集成过程非常简单，主要分为两步：初始化和循环调用。以下以项目中的 `bot/strategies.py` 为例进行说明。

### 步骤 1: 导入并初始化

在需要使用人性化延迟的类的构造函数 (`__init__`) 中，创建 `HumanizedRandomizer` 的一个实例。

```python
# 在文件顶部导入
from bot.humanizer import HumanizedRandomizer

class YourStrategy:
    def __init__(self):
        # ... 其他初始化代码 ...

        # 创建一个 Humanizer 实例，并存为成员变量。
        # 您可以调整 urgency 参数来影响“虚拟人格”的整体节奏。
        # urgency=0.2 -> 悠闲，从容不迫
        # urgency=0.8 -> 赶时间，雷厉风行
        self.humanizer = HumanizedRandomizer(urgency=0.7)
```

**重要原则：**
*   **单一实例原则**：在一次完整的自动化任务期间（例如，从脚本启动到停止），请始终使用**同一个** `Humanizer` 实例。这至关重要，因为它能确保状态的连续积累和演变。
*   **避免重复创建**：切勿在循环的每一次迭代中都创建一个新的 `HumanizedRandomizer()` 实例，否则将失去所有长期模拟（如疲劳积累、模型演化）的意义。

### 步骤 2: 在操作后调用 `.wait()` 方法

在您的主逻辑循环中，每完成一个需要人性化间隔的操作后，立即调用 `self.humanizer.wait()` 方法，并将操作结果作为参数传入。

这是与系统交互的唯一核心接口。

```python
# 示例：一个选怪和攻击的循环 (v3.0: 处理失误指令)
while self.is_running:
    # 1. 执行核心操作
    found_target = self.select_target() # 可能是点击、找图等

    # 2. 将操作结果反馈给 Humanizer
    command = None
    if found_target:
        print("成功选中目标！")
        command = self.humanizer.wait(success=True)
    else:
        print("选怪失败。")
        command = self.humanizer.wait(success=False)
    
    # 3. 检查并执行 Humanizer 返回的指令
    if command and command.get('type') == 'mistake':
        print(f"收到失误指令: {command}")
        self.handle_mistake(command) # 您需要实现这个方法来处理失误
        # 如果是严重失误，可以选择 continue 跳过本次循环
        if command.get('action') in ['wrong_click', 'repeat_last_action']:
            continue

    # 4. 如果没有失误，或者失误不严重，继续正常流程
    if found_target:
        self.attack()
        # 攻击后也可以再次调用 wait
        attack_command = self.humanizer.wait(success=True)
        if attack_command:
            self.handle_mistake(attack_command)

```

**核心交互：**
*   `wait(success: bool)` 是您唯一需要调用的核心方法。它在绝大多数情况下返回 `None`。
*   **（v3.0 新增）处理返回值**：`wait()` 方法现在有极小的概率返回一个“失误指令”字典。您的代码需要检查返回值，如果非 `None`，则应根据指令内容执行相应的“失误”操作（例如：额外等待、随机点击、重复动作等）。
*   `success=True` 会使“虚拟人格”的专注度和耐心得到提升，行为趋于稳定高效。
*   `success=False` 会消耗专注度和耐心，更容易触发“烦躁”、“分心”等不稳定行为模式，**同时也略微提高犯错的概率**。

## 总结

`HumanizedRandomizer` 的设计将复杂的随机性模拟与您的业务逻辑完全解耦。您只需要关注业务流程的实现和结果，系统会自动处理所有“人性化”的细节，让您的代码更清晰，行为更难以预测。