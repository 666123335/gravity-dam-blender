# -*- coding: utf-8 -*-
# v6 学术论文：基于Blender的混凝土重力坝三维建模与程序化场景可视化研究
# 依赖 python-docx；运行前需已渲染出 shots_v6/ 过程图与 renders/ 成品图
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# 项目根 = 脚本上一级目录（gravity_dam/）；输出 docx 放项目根的上一级
BASE = Path(__file__).resolve().parent.parent
SHOTS = BASE / "shots_v6"
RENDERS = BASE / "renders"
OUT = BASE.parent / "混凝土重力坝Blender三维建模论文_v6.docx"

doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.5); sec.bottom_margin = Cm(2.5)
sec.left_margin = Cm(2.5); sec.right_margin = Cm(2.5)

def set_font(run, cn='宋体', en='Times New Roman', size=10.5, bold=False):
    run.font.name = en; run.font.size = Pt(size); run.font.bold = bold
    run._element.rPr.rFonts.set(qn('w:eastAsia'), cn)

def body(text, indent=True, sa=4):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.5; pf.space_before = Pt(0); pf.space_after = Pt(sa)
    if indent: pf.first_line_indent = Pt(21)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    set_font(p.add_run(text), cn='宋体', size=10.5)
    return p

def h1(t):
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(12); p.paragraph_format.space_after = Pt(6)
    set_font(p.add_run(t), cn='黑体', size=12, bold=True)

def h2(t):
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(3)
    set_font(p.add_run(t), cn='黑体', size=10.5, bold=True)

def figure(name, caption, width=13.5):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(1)
    p.add_run().add_picture(str(SHOTS/name), width=Cm(width))
    c = doc.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_after = Pt(8)
    set_font(c.add_run(caption), cn='黑体', size=9)

def figure_final(caption, width=13.0):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(1)
    p.add_run().add_picture(str(RENDERS/"gravity_dam_v6_final.png"), width=Cm(width))
    c = doc.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_after = Pt(8)
    set_font(c.add_run(caption), cn='黑体', size=9)

t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
t.paragraph_format.space_after = Pt(10)
set_font(t.add_run('基于Blender的混凝土重力坝三维建模与程序化场景可视化研究'), cn='黑体', size=18)

au = doc.add_paragraph(); au.alignment = WD_ALIGN_PARAGRAPH.CENTER
au.paragraph_format.space_after = Pt(2)
set_font(au.add_run('【作者姓名】'), cn='楷体', size=12)
unit = doc.add_paragraph(); unit.alignment = WD_ALIGN_PARAGRAPH.CENTER
unit.paragraph_format.space_after = Pt(10)
set_font(unit.add_run('（华北水利水电大学 水利学院，河南 郑州 450046）'), cn='宋体', size=9)

ab = doc.add_paragraph(); ab.paragraph_format.line_spacing = 1.5; ab.paragraph_format.space_after = Pt(3)
set_font(ab.add_run('摘要：'), cn='黑体', size=9, bold=True)
set_font(ab.add_run(
 '针对传统二维工程图纸难以直观表达重力坝空间形体及其与上下游水流、周边地形关系的问题，本文以一座坝高60 m的'
 '混凝土重力坝为对象，采用开源三维软件Blender，按照“拟定梯形断面—沿坝轴线挤出成体—补充溢流与坝顶防护细部—'
 '多层分形噪声位移生成起伏河谷地形—布置反射水面—程序化散布植被—赋予程序化PBR材质—HOSEK天光与布光—'
 'Cycles渲染”的技术路线完成三维建模与场景可视化。模型依次建立了坝体、3座溢流闸墩与2扇钢闸门、溢流堰面、'
 '坝顶道路、防浪墙、防护栏杆、消力池与护坦；采用多层正弦叠加的分形噪声（FBM）对规则网格顶点做竖向位移，'
 '生成河谷下凹、两侧山体环抱的起伏地形；布置低粗糙度反射的上游水库与下游河道水面；以“圆柱树干＋三层圆锥叠合的'
 '针叶松树”程序化生成树木并沿山坡随机散布；使用双层噪声分别控制颜色斑驳与粗糙度的混凝土程序化PBR材质，'
 '配合HOSEK天空环境、平行主光与补光，通过Cycles OPTIX GPU加速、512采样与降噪输出成品图。结果表明，所建模型'
 '能够清晰表达竖直上游面、下游斜坡面、溢流结构、坝顶防护体系、上下游水位与环抱山体的空间关系，可为重力坝'
 '结构形态的课堂教学与方案初步表达提供直观支持。'), cn='仿宋', size=9)

kw = doc.add_paragraph(); kw.paragraph_format.line_spacing = 1.5
set_font(kw.add_run('关键词：'), cn='黑体', size=9, bold=True)
set_font(kw.add_run('混凝土重力坝；Blender；三维建模；分形噪声地形；程序化植被；Cycles渲染；可视化'), cn='仿宋', size=9)

h1('1  引言')
body('重力坝是依靠坝体自重产生的抗滑力维持稳定的挡水建筑物，具有结构简单、施工方便、对地质条件适应性较强'
 '等优点，是水利水电工程中应用最广泛的坝型之一。在传统教学与设计中，重力坝的形体主要依靠平面图、剖面图等'
 '二维图纸表达，初学者需要在头脑中将多张图纸投影拼合为立体形态，难以直接把握上游面、下游斜坡面、溢流闸墩、'
 '坝顶防护结构、上下游水位与周边山体之间的空间关系，教学与方案沟通效率较低。')
body('随着计算机图形学与建筑信息模型技术的发展，三维可视化已成为水工建筑物设计与教学的重要辅助手段。商业BIM'
 '软件功能完整但授权成本较高，而开源软件Blender具备建模、程序化材质、程序化地形、灯光与渲染的完整功能，'
 '且免费可获取，适合在缺乏专业BIM软件与外部贴图素材的条件下，以纯程序化方式完成建筑形体与周边环境的三维'
 '表达。本文以混凝土重力坝为研究对象，利用Blender完成从设计断面到三维实体的建模，补充溢流、消能与坝顶防护'
 '等细部构造，并以分形噪声位移生成起伏河谷地形、程序化生成水面与植被，采用程序化PBR材质、HOSEK天光与'
 '布光，通过Cycles渲染器输出高质量成品图，为重力坝结构形态的直观教学提供参考。')

h1('2  混凝土重力坝结构与剖面设计')
h2('2.1  工作原理与主要荷载')
body('混凝土重力坝的基本工作原理是依靠坝体自身重量在坝基面上产生的摩擦力与抗剪断力，抵抗上游库水对坝面的'
 '水平推力，使坝体不发生沿基面的滑动或倾覆。作用于坝体的主要荷载包括：坝体自重、上游静水压力（水压力随水深'
 '线性增大）、坝底扬压力、下游静水压力、泥沙压力、浪压力以及地震作用等。为充分利用自重抗滑，重力坝断面'
 '较为宽厚，上游面通常近于竖直，下游面做成斜坡，并在坝顶设置溢流闸墩、闸门、防浪墙与交通道路等细部结构，'
 '在坝趾下游设置消力池以消耗下泄水流能量。')
h2('2.2  剖面尺寸拟定')
body('重力坝的典型剖面为上窄下宽的梯形。设坝高为H，坝顶宽为a，坝底宽为B，下游面坡率m为下游面水平投影与'
 '竖直高度之比。本模型参照中小型重力坝的常用比例取值：坝高H=60 m，坝顶宽a=6 m，坝底宽B=51 m，下游坡率'
 'm=0.75，坝长L=120 m，正常蓄水位取45 m（低于坝顶15 m以保留安全超高），中部设3座溢流闸墩与2扇钢闸门。'
 '上述尺寸用于形体表达，不替代工程设计中的抗滑稳定与应力验算。')

h1('3  Blender建模与渲染技术方案')
h2('3.1  断面拉伸成坝体与细部构造')
body('重力坝是沿坝轴线等断面延伸的长条结构体，因此采用“断面拉伸法”：先在垂直于坝轴线的剖面上绘制梯形设计'
 '断面（上游趾、下游趾、下游坝顶、上游坝顶四点围成），再将该断面沿坝轴线（Y方向）向两侧各延伸60 m、合计'
 '120 m，挤出形成封闭的三维坝体实体，并对可见棱边施加小倒角以避免边缘过于锐利。在主坝体基础上按水工构造'
 '依次补充细部：中部溢流段布置3座混凝土闸墩，墩间设2扇钢闸门与倾斜溢流堰面；坝顶铺设沥青道路，上游侧修建'
 '3.2 m高防浪墙，道路两侧每隔6 m设置金属立柱并连接双道扶手形成防护栏杆；坝趾下游修建消力池与护坦板以'
 '消能防冲。坝体主体与溢流、消力细部构造如图1所示。')
figure('02_dam.png', '图1  断面拉伸形成的坝体主体与溢流闸墩、闸门、消力池细部构造')

h2('3.2  分形噪声位移生成起伏河谷地形')
body('为避免早期模型中规则台阶块体堆砌山体的“沙盘感”，本模型以纯程序化方式生成地形：先在顺河方向（X）与'
 '垂直坝轴方向（Y）上铺设间距3 m的规则网格，再对每个网格顶点的竖向坐标Z施加多层正弦叠加的分形噪声（FBM，'
 '4个倍频程、振幅逐次减半）位移；同时令河谷沿顺河方向下凹至河床高程，两侧山体随距河谷的水平距离线性抬升'
 '并在约55 m高程处封顶，形成河谷下凹、两侧山峦环抱的自然起伏形态。该方法无需外部地形贴图或扫描数据，即可'
 '得到连续、有层次的坡地表面，如图2所示。')
figure('03_terrain.png', '图2  多层分形噪声位移生成的起伏河谷地形网格')

h2('3.3  上下游水面布置')
body('在地形之上分别布置两块低粗糙度、半透明蓝色的反射水面平面：上游侧建立至45 m正常蓄水位的水库水面，'
 '下游侧在消力池后建立浅水河道水面。水面材质以低粗糙度配合环境反射表现平静水面，并叠加微弱波纹法线，'
 '避免使用厚重的实体水体盒，如图3所示。')
figure('04_water.png', '图3  上游水库与下游河道反射水面布置')

h2('3.4  程序化针叶树散布')
body('植被采用程序化生成：以细圆柱作为树干，在其上方由下而上叠合三层半径递减的圆锥，形成下宽上窄的针叶松树'
 '轮廓，组合成单棵树木；再按山坡高程与随机种子在两侧山坡高处随机布置，自动避开坝体与水面区域，形成疏密自然'
 '的林带，如图4所示。该方式以少量基础几何体经随机缩放与散布形成成片植被，避免逐棵手工建模。')
figure('05_trees.png', '图4  程序化三层圆锥针叶树沿两侧山坡随机散布')

h2('3.5  双层噪声程序化PBR材质')
body('模型采用基于物理的渲染（PBR）材质。借鉴开源程序化PBR材质库“基础色噪声变化＋粗糙度噪声变化＋凹凸”的'
 '节点思路，坝体、闸墩、堰面与防浪墙采用双层噪声混凝土材质：第一层噪声（尺度6、细节4）经色阶映射控制表面'
 '浅灰到灰白的颜色斑驳，第二层噪声（尺度25）映射到粗糙度输入，使不同部位粗糙度在0.82～0.96间自然变化，'
 '并以第一层噪声驱动Bump产生微弱水泥凹凸，避免大面积纯白塑料感；地形使用大尺度噪声生成草褐相间的岩土'
 '材质；水面使用半透明蓝色低粗糙度反射材质；针叶树冠使用深绿、树干使用棕褐；闸门与栏杆使用高金属度金属'
 '材质；坝顶道路使用深灰色沥青。各材质参数符合物理取值范围，效果如图5所示。')
figure('06_materials.png', '图5  双层噪声程序化PBR材质赋予效果')

h2('3.6  HOSEK天光、布光与Cycles渲染')
body('环境采用Blender内置HOSEK-WILKIE天空纹理作为天光，设定太阳高度角与方位，提供自然的天空渐变与环境'
 '照明；灯光采用三点布光法：在斜上方放置暖白平行日光作为主光并投射软阴影，对侧放置柔光补光减弱暗部，'
 '分离主体与背景，如图6所示。渲染选用Cycles渲染器，启用OPTIX GPU加速，设置512采样并开启OpenImageDenoise'
 '降噪，色彩管理采用AgX（Medium High Contrast），输出1920×1080成品图。')
figure('07_lights.png', '图6  HOSEK天空环境与平行主光、补光布置')

h1('4  建模实现与可视化结果分析')
body('按照上述技术路线，模型完整表达了重力坝的主要组成部分与周边环境：竖直的上游面挡水、倾斜的下游面传力、'
 '中部溢流闸墩与闸门控制泄流、坝顶道路与防浪墙栏杆构成防护体系，坝趾消力池承接下泄水流；分形噪声地形'
 '形成环抱河谷的起伏山坡，上下游水面标明水位关系，程序化树木沿山坡散布。与早期单一棱柱体及台阶块体模型'
 '相比，本模型以程序化起伏地形、反射水面与成片植被替代规则堆砌，配合程序化材质与光线追踪渲染，显著改善了'
 '形体的空间真实感与环境完整度。模型主要几何与构造参数见表1，Cycles渲染成品如图7所示。')

cap = doc.add_paragraph(); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
cap.paragraph_format.space_before = Pt(6); cap.paragraph_format.space_after = Pt(2)
set_font(cap.add_run('表1  重力坝模型主要几何与构造参数'), cn='黑体', size=9)

rows = [
    ('参数', '符号', '取值'),
    ('坝高', 'H', '60 m'),
    ('坝顶宽', 'a', '6 m'),
    ('坝底宽', 'B', '51 m'),
    ('下游坡率（水平∶竖直）', 'm', '0.75'),
    ('坝长', 'L', '120 m'),
    ('溢流闸墩', '—', '3座'),
    ('钢闸门', '—', '2扇'),
    ('防浪墙高', '—', '3.2 m'),
    ('正常蓄水位', '—', '45 m（超高15 m）'),
    ('地形网格间距', '—', '3 m'),
    ('地形分形噪声倍频程', '—', '4层'),
    ('程序化植被', '—', '三层圆锥针叶树，山坡随机散布'),
]
table = doc.add_table(rows=len(rows), cols=3)
table.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, row in enumerate(rows):
    for j, val in enumerate(row):
        cell = table.cell(i, j); cell.text = ''
        cp = cell.paragraphs[0]; cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_font(cp.add_run(val), cn=('黑体' if i == 0 else '宋体'), size=9, bold=(i == 0))

def set_border(cell, edge, sz, val='single'):
    tcPr = cell._tc.get_or_add_tcPr()
    b = tcPr.find(qn('w:tcBorders'))
    if b is None:
        b = OxmlElement('w:tcBorders'); tcPr.append(b)
    el = OxmlElement(f'w:{edge}')
    el.set(qn('w:val'), val); el.set(qn('w:sz'), str(sz))
    el.set(qn('w:space'), '0'); el.set(qn('w:color'), '000000')
    b.append(el)

n = len(rows)
for j in range(3):
    set_border(table.cell(0, j), 'top', 12)
    set_border(table.cell(0, j), 'bottom', 6)
    set_border(table.cell(n-1, j), 'bottom', 12)
    for i in range(1, n):
        set_border(table.cell(i, j), 'left', 0, 'none')
        set_border(table.cell(i, j), 'right', 0, 'none')

figure_final('图7  重力坝模型Cycles高质量渲染成品')

h1('5  结论')
body('本文利用开源软件Blender完成了一座坝高60 m混凝土重力坝的三维建模与程序化场景可视化，采用断面拉伸法'
 '得到坝体实体，补充了溢流闸墩、钢闸门、溢流堰、消力池护坦、坝顶道路、防浪墙与栏杆等细部构造；以分形噪声'
 '位移生成起伏河谷地形，以反射平面布置上下游水面，以“树干＋三层圆锥”程序化生成散布的针叶树；采用双层噪声'
 '混凝土PBR材质、HOSEK天光与三点布光，并经Cycles GPU降噪渲染输出成品图。建模方法参考了GitHub开源程序化'
 'PBR材质库的节点思路，整套建模脚本、渲染图与论文已整理为开源工程仓库便于复用。成果能够直观呈现重力坝及其'
 '与水流、山体、植被的空间关系，可用于课堂演示和方案初步表达。')
body('受篇幅、软件定位与纯程序化手段限制，本模型为形体示意，地形与植被几何较为简化，未包含坝内廊道、启闭'
 '设备、详细消能工与钢筋构造，也未进行抗滑稳定与应力计算；受本机网络环境限制，未能直接接入外部真实PBR贴图、'
 'HDRI环境与扫描地形。后续可在网络可达条件下引入真实PBR贴图与扫描地形，补充细部构造，并结合水力学与'
 '结构力学方法开展稳定和应力分析，使模型由可视化表达走向辅助设计分析。')

h1('参考文献')
refs = [
    '[1] 林继镛. 水工建筑物[M]. 5版. 北京: 中国水利水电出版社, 2009.',
    '[2] 潘家铮. 重力坝设计[M]. 北京: 水利电力出版社, 1987.',
    '[3] 张光斗, 王光纶. 水工建筑物[M]. 北京: 中国水利水电出版社, 1994.',
    '[4] Blender Foundation. Blender 5.3 Documentation[EB/OL]. [2026-12-15]. https://docs.blender.org/.',
    '[5] egenbearo1986. Patinel Shader: Procedural PBR Material Library for Blender[EB/OL]. [2026-12-15]. https://github.com/egenbearo1986/patinel-shader.',
]
for ref in refs:
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.left_indent = Pt(21); p.paragraph_format.first_line_indent = Pt(-21)
    set_font(p.add_run(ref), cn='宋体', size=9)

doc.save(str(OUT))
print('PAPER_SAVED', OUT)
