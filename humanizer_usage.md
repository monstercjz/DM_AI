# HumanizedRandomizer 系统使用说明 (v3.6)

## 核心理念

`HumanizedRandomizer` 旨在提供一个高度复杂且难以预测的人性化行为引擎。它不再是一个简单的随机延迟生成器，而是一个拥有“虚拟人格”的复杂模拟系统。

系统的核心思想是**状态驱动**：
1.  在任务开始前，创建一个 `HumanizedRandomizer` 实例，代表一个具有独立“人格”和特定任务场景的虚拟操作者。
2.  在每次操作后，通过调用 `.wait()` 方法，将操作结果（成功/失败）和任务类型反馈给系统。
3.  系统会根据收到的信息，结合其内部的**生理/心理状态**（精力、疲劳）、**情绪**（冷静、兴奋、烦躁）、**环境干扰**、**生物节律**和**学习技能**，自动执行一次符合当前复杂状态的、高度随机化的等待。

v3.6 版本引入了“行为心理学”与“认知科学”模型，使其行为在宏观和微观上都更贴近真实人类。

## 使用步骤

### 步骤 1: 导入并初始化

在需要使用人性化延迟的类的构造函数 (`__init__`) 中，创建 `HumanizedRandomizer` 的一个实例。

```python
# 在文件顶部导入
from bot.humanizer import HumanizedRandomizer

# 示例：自定义一个“输入错误”的失误类型
def custom_typo_mistake():
    return {'type': 'mistake', 'action': 'type_wrong_char', 'char': random.choice('abcdefg')}

class YourStrategy:
    def __init__(self):
        # ... 其他初始化代码 ...

        # === 初始化 Humanizer ===
        # 1. avg_rhythm_ms: 期望的平均操作节拍（毫秒），例如 800ms。
        # 2. scene: 根据任务类型选择场景预设。
        #    - "default": 适用于大多数常规任务。
        #    - "high_precision": 适用于需要高精度、低犯错率的任务（如数据录入）。
        #    - "casual": 适用于休闲任务，容忍更高犯错率和情绪波动（如游戏）。
        # 3. custom_mistakes: (可选) 传入一个字典来注册自定义的失误类型。
        self.humanizer = HumanizedRandomizer(
            avg_rhythm_ms=800,
            scene="default",
            custom_mistakes={"typo": custom_typo_mistake}
        )
```

**重要原则：**
*   **单一实例原则**：在一次完整的自动化任务期间，请始终使用**同一个** `Humanizer` 实例。这至关重要，因为它能确保状态（如疲劳、技能）的连续积累和演变。
*   **避免重复创建**：切勿在循环的每一次迭代中都创建一个新的实例，否则将失去所有长期模拟的意义。

### 步骤 2: 在操作后调用 `.wait()` 方法

在您的主逻辑循环中，每完成一个操作后，立即调用 `self.humanizer.wait()` 方法，并将**操作结果**和**任务类型**作为参数传入。

```python
# 示例：一个更完整的循环，处理所有可能的指令
while self.is_running:
    # 1. 执行核心操作，并获取结果
    found_target = self.select_target() # 这是一个点击操作

    # 2. 将结果和任务类型反馈给 Humanizer
    command = self.humanizer.wait(success=found_target, task_type="click")
    
    # 3. 检查并处理 Humanizer 可能返回的指令
    if command:
        print(f"收到 Humanizer 指令: {command}")
        if command.get('type') == 'mistake':
            self.handle_mistake(command) # 您需要实现这个方法来处理失误
            # 如果是严重失误，可以选择 continue 跳过本次循环
            if command.get('action') in ['wrong_click', 'typo']:
                continue
        elif command.get('type') == 'exploration':
            self.try_alternative_path() # 尝试一些非常规操作
            continue

    # 4. 如果没有指令，或者指令不影响主流程，继续正常操作
    if found_target:
        self.attack()
        # 攻击后再次调用 wait
        self.humanizer.wait(success=True, task_type="action")

```

**核心交互：**
*   `wait(success: bool, task_type: str = "default")` 是您唯一需要调用的核心方法。
*   **处理返回值**：`wait()` 方法现在可能返回 `None`（正常情况）、“失误”指令或“探索”指令。您的代码需要检查并处理这些返回值。
*   `success=True` 会提升专注度、耐心和**技能等级**。
*   `success=False` 会消耗专注度和耐心，更容易触发不稳定行为，并略微提高犯错概率。
*   `task_type` 会影响行为的微观节奏（如 "input" 比 "click" 延迟稍长），并有助于触发“心流”状态。

## 高级特性解读 (v3.6)

新版 `Humanizer` 的行为由以下内部模型共同驱动：

*   **场景预设 (`scene`)**: 在初始化时决定了“人格”的基础行为模式，如犯错率、情绪波动阈值等。
*   **环境干扰**: 模拟外部环境的随机干扰，会不可预测地影响专注度。
*   **情绪状态机**: 包含“冷静”、“不耐烦”、“烦躁”以及新增的“兴奋”状态。情绪变化引入了“惯性”，不会因单次事件而剧烈波动。
*   **主动休息**: 除了因疲劳导致的“被动走神”，模型还会根据运行总时长进行“主动休息”，更符合人类作息。
*   **技能学习 (`skill_level`)**: 随成功操作次数缓慢提升，会系统性地降低基础操作延迟，模拟“熟能生巧”。
*   **生物钟**: 模拟约90分钟的注意力周期，让专注度可以周期性地自然恢复。
*   **短期记忆与上下文**: 记录最近的操作类型，当连续执行相同任务时会触发“心流”效应，微弱提升专注度。
*   **探索机制**: 极小概率触发，要求上层逻辑执行非常规操作，打破固定模式。
*   **行为指纹扰动**: 在模型长期演化时，会小概率重置情绪状态，防止形成可被识别的长期行为规律。

## 总结

`HumanizedRandomizer` 的设计将复杂的随机性模拟与您的业务逻辑完全解耦。您只需要关注业务流程的实现和结果，系统会自动处理所有“人性化”的细节，让您的程序行为在心理学和认知科学层面都更难以预测。