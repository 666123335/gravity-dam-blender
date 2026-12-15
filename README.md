# 混凝土重力坝 Blender 程序化三维建模与 Cycles 渲染

基于开源三维软件 Blender 5.3 的混凝土重力坝（坝高60 m）程序化三维建模与场景可视化工程。全部形体、地形、水面、植被与材质均以纯程序化方式生成，不依赖外部贴图、HDRI 或扫描模型，使用 Cycles OPTIX GPU 加速渲染。

## 目录结构

```
gravity-dam-blender/
├── README.md
└── scripts/
    ├── build_dam_v6.py        # Blender 建模脚本（断面拉伸坝体＋FBM地形＋水面＋针叶树＋PBR材质＋布光＋渲染）
    └── generate_paper_v6.py  # 论文 docx 生成脚本（python-docx，含三线表与插图）
```

## 技术路线

1. 断面拉伸法绘制梯形设计断面，沿坝轴线挤出成体，补充溢流闸墩、钢闸门、溢流堰、坝顶道路、防浪墙、防护栏杆、消力池与护坦；
2. 多层分形噪声（FBM，4 倍频程）对 3 m 间距规则网格做竖向位移，生成河谷下凹、两侧山体环抱的起伏地形；
3. 布置低粗糙度反射的上游水库（45 m 蓄水位）与下游河道水面；
4. 程序化生成“圆柱树干＋三层递减圆锥”针叶松树，沿山坡高程随机散布；
5. 双层噪声混凝土 PBR 材质（噪声1控颜色斑驳、噪声2控粗糙度变化、Bump 凹凸），HOSEK-WILKIE 天空天光＋平行主光与补光；
6. Cycles 渲染：512 采样、OpenImageDenoise 降噪、AgX 色彩管理、1920×1080。

## 主要几何参数

| 参数 | 取值 |
|---|---|
| 坝高 H | 60 m |
| 坝顶宽 a | 6 m |
| 坝底宽 B | 51 m |
| 下游坡率（水平∶竖直） | 0.75 |
| 坝长 L | 120 m |
| 溢流闸墩 / 钢闸门 | 3 座 / 2 扇 |
| 正常蓄水位 | 45 m（超高15 m） |
| 地形网格间距 | 3 m |

## 运行方式

- 安装 Blender 5.3（需 NVIDIA GPU 以启用 OPTIX），Python 环境安装 `python-docx`；
- 建模：以 `--python scripts/build_dam_v6.py` 方式在 Blender 中运行，自动分阶段建模、抓取过程截图并渲染成品；
- 论文：先完成建模与渲染，再运行 `python scripts/generate_paper_v6.py`（依赖 shots_v6/ 过程图与 renders/ 成品图），生成 docx。

## 说明

- 本模型为课堂教学与方案表达的形体示意，未包含坝内廊道、启闭设备、详细消能工与钢筋构造，也未做抗滑稳定与应力验算；
- 受本机网络环境限制，未接入外部真实 PBR 贴图、HDRI 与扫描地形，全部为程序化生成；
- 渲染成品图（PNG）、工程文件（.blend）与论文 docx 为二进制，随工程本地附存，未纳入本仓库文本通道。

## 参考

- 林继镛. 水工建筑物[M]. 5版. 北京: 中国水利水电出版社, 2009.
- Blender Foundation. Blender 5.3 Documentation. https://docs.blender.org/
- 程序化 PBR 节点思路参考开源项目 egenbearo1986/patinel-shader.
