# 混凝土重力坝 Blender 程序化三维建模与 Cycles 渲染

基于开源三维软件 Blender 5.3 的混凝土重力坝（坝高 60 m）程序化三维建模与场景可视化工程。形体、地形、水面、植被与材质以程序化方式生成，使用 Cycles OPTIX GPU 加速渲染。仓库内同时保留 v6（纯程序化初版）与 v7（写实工程风迭代版）两代成果。

## 目录结构

```
gravity-dam-blender/
├── README.md
├── NETWORK.md                     # 国内网络/GitHub 通道与 SSH 免密推送说明
├── .gitignore
├── scripts/
│   ├── build_dam_v6.py            # v6 建模脚本（断面拉伸＋FBM地形＋水面＋针叶树＋PBR＋布光＋渲染）
│   ├── generate_paper_v6.py       # v6 论文 docx 生成脚本（python-docx，三线表＋插图）
│   ├── build_dam_v7.py            # v7 建模脚本（内置图元树＋倾斜堰面＋双层噪声混凝土＋木纹PBR＋三视角）
│   └── generate_paper_v7.py       # v7 论文 docx 生成脚本
├── shots_v6/                      # v6 建模过程截图
├── shots_v7/                      # v7 有效建模过程截图（02坝体 / 04地形水面 / 06整体赋色）
├── renders/                       # Cycles 成品渲染图（v6_final 与 v7 三视角）
├── models/                        # .blend 工程文件（v6 / v7）
├── assets/                        # CC0 素材：木纹PBR三件套、草地漫反射/法线贴图、蓝天日出HDRI环境
└── papers/                        # 生成的论文 docx（v7）
```

## v7 技术路线（当前版本）

1. 断面拉伸法绘制梯形设计断面，沿坝轴线（Y）挤出成体，补充 3 座溢流闸墩、2 扇钢闸门、**顺下游坡倾斜的四边形溢流堰面**、坝顶道路、3.2 m 防浪墙、防护栏杆、木质甲板与消力池护坦；
2. 5 层倍频程分形噪声（FBM）对 2.5 m 间距规则网格做竖向位移，生成河谷下凹、两侧山体环抱的起伏地形，坝体投影区压平至基岩并平滑过渡；
3. 布置半透明（α=0.86、透射 0.2）低粗糙度反射水面，表达 45 m 蓄水位上游水库与下游河道，映出坝体与林木倒影；
4. **内置圆柱图元树干＋三层递减内置圆锥图元**程序化生成 120 棵针叶松树，沿两侧坝肩缓坡（|y|∈[38,96]）随机散布；
5. 双层噪声混凝土 PBR：噪声1（Scale 4.5）控 0.38→0.80 颜色斑驳并驱动 Bump，噪声2（Scale 20）控 0.78→0.95 粗糙度；坝顶木质甲板接入 CC0 木纹 PBR 三件套（albedo/normal/roughness）；环抱地形平铺草地漫反射＋法线贴图（22 倍重复）；
6. 蓝天日出 HDRI（blouberg_sunrise_2_1k.hdr）经 ShaderNodeTexEnvironment 接入世界背景，提供天空渐变、日照方向与环境反射，辅以暖白平行主光（SUN 3.5）＋柔光补光（AREA 900）；Cycles OPTIX，512 采样、OpenImageDenoise 降噪、AgX（Medium High Contrast）、1920×1080；
7. 三视角输出：高空斜俯全景、上游迎水面正视、下游背水俯视。

## 主要几何参数

| 参数 | 取值 |
|---|---|
| 坝高 H | 60 m |
| 坝顶宽 a | 6 m |
| 坝底宽 B | 51 m |
| 下游坡率（水平∶竖直） | 0.75 |
| 坝长 L | 120 m |
| 溢流闸墩 / 钢闸门 | 3 座 / 2 扇 |
| 防浪墙高 | 3.2 m |
| 正常蓄水位 | 45 m（超高 15 m） |
| 地形网格间距（v7） | 2.5 m |
| 程序化植被（v7） | 内置图元三层圆锥针叶树 120 棵 |

## 运行方式

- 安装 Blender 5.3（需 NVIDIA GPU 以启用 OPTIX），Python 环境安装 `python-docx`；
- v7 建模：以 `--python scripts/build_dam_v7.py` 在 Blender 中运行，自动分阶段建模、抓取过程截图并渲染三视角成品；
- v7 论文：完成建模渲染后运行 `python scripts/generate_paper_v7.py`（依赖 shots_v7/ 过程图与 renders/ 成品图），生成 docx；
- v6 对应使用 `build_dam_v6.py` 与 `generate_paper_v6.py`，过程图取自 shots_v6/。

## 说明

- 本模型为课堂教学与方案表达的形体示意，未包含坝内廊道、启闭设备、详细消能工与钢筋构造，也未做抗滑稳定与应力验算；
- 混凝土主体为程序化噪声而非真实扫描贴图，针叶树为低模几何、未使用扫描地形；已接入草地贴图、蓝天 HDRI 环境与木纹 CC0 PBR；
- 渲染成品图（PNG）、工程文件（.blend）、素材与论文 docx 为二进制，已随仓库附存。

## 参考

- 林继镛. 水工建筑物[M]. 5版. 北京: 中国水利水电出版社, 2009.
- 潘家铮. 重力坝设计[M]. 北京: 水利电力出版社, 1987.
- Blender Foundation. Blender 5.3 Documentation. https://docs.blender.org/
- 木纹 PBR 素材来源：playtex-ai/creator-playground（CC0）。
- 草地漫反射/法线贴图与蓝天 HDRI 来源：mrdoob/three.js r160 示例库 examples/textures（经 gcore.jsdelivr.net 镜像下载）。
