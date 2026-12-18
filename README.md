# Abyss Origins · 巨人之杯

**《来自深渊》非官方同人游戏 · Unity 6 / URP · 第三人称探索**

从大断层的末端出发，沿巨人之杯的外壁向下，在娜娜奇的隐居处歇脚，穿过死晶洞与不屈花园，最后抵达亡骸之海的岸边。我们想让玩家既能从崖边看见下一段路，也能真的走到那里。

![第四层路线剖面图，27 个站点从深度 6920 米延伸到 12020 米](Docs/Route.svg)

*图中每个点对应一个站点，横轴按游戏内路线参数排列，纵轴为设定深度。位置和深度取自 [Descent.cs](Assets/Moss/Reach/Descent.cs)。部分连接路段和地貌是为连续探索设计的原创延伸。*

> **仓库范围**　这里发布的是限非商业使用的源码。模型、贴图、音频、场景、预制体和烘焙数据未随仓库分发。克隆后可以运行下方的独立检查，完整游戏需要另行准备资产和场景。

## 一条可以连续走完的路

完整原型提供 **27 个站点**。可以用图册选择落点，也可以沿同一条路穿过第四层。雷古、莉可和娜娜奇共用探索控制器，各自保留步幅、姿态和装备的运动方式。生物按生境和随机种子分布，回到原地时可以再次遇见同一批生物。

目前重点是探索、移动手感和风格化渲染。战斗、任务和完整剧情仍在开发范围之外。

## 先跑一次不需要美术资产的检查

在 Windows 下安装 Unity **6000.7.0f1** 编辑器，进入仓库根目录，用 PowerShell 运行下列命令。脚本使用编辑器随附的 Mono 编译器，无需启动 Unity 窗口或下载资源包。

```powershell
.\Tests\SourceCheck\Run.ps1
```

如果编辑器安装在其他位置，传入对应的 `Editor\Data` 目录即可。

```powershell
.\Tests\SourceCheck\Run.ps1 -EditorData 'D:\Unity\6000.7.0f1\Editor\Data'
```

[独立检查](Tests/SourceCheck/SourceCheck.cs)直接编译游戏使用的地形函数和移动控制器。它核对 27 个站点及 577 个中心线采样点，再用一块带边界的平地测试 15、30、60、120 Hz 下的行走、跑步和制动。成功时会看到类似输出。

```text
Terrain: 27 landmarks, 577 samples, 6920 to 12020 m
 60 Hz  walk 1.025 m/s  run 2.325 m/s  coast 0.150 m
```

平地替身只用于这个检查。真实地形碰撞、渲染和角色动作还需要完整工程中的资源。

## 读代码的三条路线

### 1. 地图如何从一条线长出来

[Descent](Assets/Moss/Reach/Descent.cs) 用沿路位置和横向偏移描述地形。同一个平面位置可能对应不同高度的几圈山路，因此定位时还要用当前行程判断角色在哪一圈。[FourthGround](Assets/Moss/Reach/FourthGround.cs) 负责可通行区域和高度查询，[FourthWorld](Assets/Moss/Reach/FourthWorld.cs) 组织镜头附近的场景。

### 2. 转动镜头时，脚下如何跟着转

[Exploration](Assets/Moss/Exploration.cs) 把输入转换为相对镜头的移动方向。[TrailMotor](Assets/Moss/TrailMotor.cs) 处理加减速、转身和沿障碍物滑动，再把实际速度传给 [娜娜奇的步态](Assets/Moss/RambleMotion.cs) 和 [雷古、莉可的落脚控制](Assets/Moss/Caravan/RegStride.cs)。[OrbitRig](Assets/Moss/OrbitRig.cs) 会预判视线遮挡，在转入窄路时收近镜头。

### 3. 同一束光如何照到角色和环境

从 [Actor.shader](Assets/Moss/Actor.shader) 和 [Line.shader](Assets/Moss/Line.shader) 查看角色分色和轮廓，再读 [LayerSky](Assets/Moss/LayerSky)、[LayersFlora](Assets/Moss/LayersFlora) 与 [Wildlife](Assets/Moss/Wildlife)。它们分别处理不同深度的天空与空气、植被分布，以及生物的生成和活动。

## 目录与依赖

| 目录 | 内容 |
| --- | --- |
| [Assets/Moss](Assets/Moss) | Unity 运行时、编辑器工具、ShaderLab、HLSL 和计算着色器 |
| [Art](Art) | Blender Python 制作脚本与离线烘焙工具。部分脚本需要本地母版或参考数据 |
| [Tests](Tests) | C#、Python、C++ 和 PowerShell 检查工具。除独立检查外，多数依赖完整工程或额外工具 |
| [Packages](Packages) | Unity 包清单与锁定版本，使用 URP 17.7.0 |
| [ProjectSettings](ProjectSettings/ProjectVersion.txt) | 开发使用的 Unity 编辑器版本 |

完整原型采用 URP Forward+。准备自己的资源时可从 [编辑器入口](Assets/Moss/Editor/Opening.cs) 了解场景、材质和预制体的装配约定。运行游戏的场景名是 `Dawn`，角色检查场景名是 `Study`。

## 使用许可

本项目由爱好者独立制作，与原作权利人无隶属关系。原作名称、角色、设定与相关素材的权利归各自权利人所有。

本仓库的原创代码采用 [PolyForm Noncommercial License 1.0.0](LICENSE)。可以按许可条款进行非商业使用、修改和分发。**商用需另行获得授权**。分发时请保留许可条款或其官方链接以及[必要声明](NOTICE)。本许可不授予原作或第三方素材的使用权。
